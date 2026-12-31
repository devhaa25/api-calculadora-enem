"""Abre todos os cálculos e opções em um Firefox de verdade, clica em "Ver exemplo" e procura problemas.

    .venv/bin/python tests/navegador/conferir_telas.py            # celular (360 px) e computador (1100 px)
    .venv/bin/python tests/navegador/conferir_telas.py 400        # só uma largura

Procura: erro de JavaScript, resposta vazia ou recusada, "NaN" ou "undefined" na tela, texto fora do desenho,
e fórmula, resposta ou página mais larga que a tela. Leva cerca de meio minuto por largura e precisa do Firefox instalado.
O pytest não roda este arquivo, porque ele depende do navegador.
"""

import json
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import uvicorn

sys.path.insert(0, str(Path(__file__).parents[2]))
from app.main import app  # noqa: E402

LARGURAS = (360, 1100)

ROTEIRO = r"""
const [largura, pronto] = arguments;
const problemas = [];
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  // Um quadro interno: o Firefox não abre janelas mais estreitas que 500 px.
  const quadro = document.createElement("iframe");
  quadro.style.cssText = `width: ${largura}px; height: 900px; border: 0`;
  quadro.src = "/#sumario";
  document.body.replaceChildren(quadro);
  await esperar(1500);
  const janela = quadro.contentWindow;
  const pagina = quadro.contentDocument;
  let tela = "";
  const anotar = (tipo, detalhe = "") => problemas.push([tela, tipo, String(detalhe).slice(0, 160)]);
  janela.addEventListener("error", (e) => anotar("erro de JavaScript", e.message));
  janela.addEventListener("unhandledrejection", (e) => anotar("erro de JavaScript", e.reason));
  janela.console.error = (...textos) => anotar("erro no console", textos.join(" "));
  const destinos = [...pagina.querySelectorAll("#capitulos a")].map((a) => a.getAttribute("href"));
  for (tela of destinos) {
    janela.location.hash = tela;
    await esperar(15);
    // No celular, a fórmula comprida fica em uma linha e rola dentro da caixa; o que não pode é ela ficar presa.
    for (const el of pagina.querySelectorAll("#area .preencher")) {
      const sobra = el.scrollWidth - el.clientWidth;
      el.scrollLeft = sobra;
      if (el.offsetParent && sobra > 1 && (largura > 700 || el.scrollLeft < sobra - 1)) anotar("fórmula cortada", `${sobra} px`);
      el.scrollLeft = 0;
    }
    for (const seletor of ["#modelo", "#formulario", ".proporcao"]) {
      for (const el of pagina.querySelectorAll(`#area ${seletor}`)) {
        if (el.offsetParent && el.scrollWidth > el.clientWidth + 1) anotar("fórmula mais larga que a tela", `${el.scrollWidth - el.clientWidth} px`);
      }
    }
    [...pagina.querySelectorAll("#formulario button")].find((b) => b.textContent === "Ver exemplo").click();
    const resposta = pagina.querySelector("#resposta");
    for (let i = 0; i < 200 && !resposta.hasChildNodes(); i++) await esperar(10);
    if (!resposta.hasChildNodes()) { anotar("sem resposta"); continue; }
    if (resposta.querySelector(".erro")) anotar("exemplo recusado", resposta.textContent);
    const estranho = resposta.innerText.match(/.{0,30}(NaN|undefined|Infinity|\[object).{0,30}/);
    if (estranho) anotar("texto estranho", estranho[0]);
    for (const desenho of resposta.querySelectorAll(".grafico svg:not(.amostra)")) {
      if (/NaN|undefined|Infinity/.test(desenho.outerHTML)) anotar("desenho com número inválido");
      const q = desenho.getBoundingClientRect();
      for (const texto of desenho.querySelectorAll("text")) {
        const t = texto.getBoundingClientRect();
        // A caixa do texto tem uma sobra em cima e embaixo das letras.
        if (t.width && (t.left < q.left - 1 || t.right > q.right + 1 || t.top < q.top - 4 || t.bottom > q.bottom + 4)) anotar("texto fora do desenho", texto.textContent);
      }
    }
    if (pagina.documentElement.scrollWidth > janela.innerWidth + 1) anotar("página mais larga que a tela");
  }
  pronto({ telas: destinos.length, problemas });
})();
"""


class Firefox:
    """O mínimo do protocolo Marionette, que o Firefox usa para ser controlado."""

    def __init__(self) -> None:
        self.perfil = tempfile.mkdtemp(prefix="conferir-telas-")
        with socket.socket() as livre:
            livre.bind(("127.0.0.1", 0))
            porta = livre.getsockname()[1]
        Path(self.perfil, "user.js").write_text(f'user_pref("marionette.port", {porta});\n')
        self.processo = subprocess.Popen(["firefox", "--headless", "--no-remote", "--marionette", "--profile", self.perfil],
                                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(60):
            try:
                self.conexao = socket.create_connection(("127.0.0.1", porta), 2)
                break
            except OSError:
                time.sleep(0.5)
        else:
            raise RuntimeError("O Firefox não respondeu.")
        self.conexao.settimeout(200)
        self.sobra, self.numero = b"", 0
        self._ler()
        self.mandar("WebDriver:NewSession")
        self.mandar("WebDriver:SetTimeouts", script=180_000)

    def _ler(self) -> list:
        while b":" not in self.sobra:
            self.sobra += self.conexao.recv(65536)
        tamanho, self.sobra = self.sobra.split(b":", 1)
        while len(self.sobra) < int(tamanho):
            self.sobra += self.conexao.recv(65536)
        mensagem, self.sobra = self.sobra[: int(tamanho)], self.sobra[int(tamanho):]
        return json.loads(mensagem)

    def mandar(self, comando: str, **dados):
        self.numero += 1
        texto = json.dumps([0, self.numero, comando, dados]).encode()
        self.conexao.sendall(str(len(texto)).encode() + b":" + texto)
        _, _, erro, resposta = self._ler()
        if erro:
            raise RuntimeError(erro["message"])
        return resposta

    def fechar(self) -> None:
        self.processo.terminate()
        self.processo.wait(15)
        shutil.rmtree(self.perfil, ignore_errors=True)


def ligar_servidor() -> int:
    tomada = socket.socket()
    tomada.bind(("127.0.0.1", 0))
    servidor = uvicorn.Server(uvicorn.Config(app, log_level="error"))
    threading.Thread(target=servidor.run, kwargs={"sockets": [tomada]}, daemon=True).start()
    while not servidor.started:
        time.sleep(0.1)
    return tomada.getsockname()[1]


def main() -> int:
    if not shutil.which("firefox"):
        print("O Firefox não está instalado.")
        return 2
    larguras = [int(a) for a in sys.argv[1:]] or LARGURAS
    porta = ligar_servidor()
    total = 0
    firefox = Firefox()
    try:
        for largura in larguras:
            # Uma página do próprio servidor, para o roteiro poder ler o quadro interno.
            firefox.mandar("WebDriver:Navigate", url=f"http://127.0.0.1:{porta}/estilo.css?{largura}")
            r = firefox.mandar("WebDriver:ExecuteAsyncScript", script=ROTEIRO, args=[largura])["value"]
            if not r["telas"]:
                raise RuntimeError("Nenhuma tela foi aberta: o sumário não carregou.")
            print(f"{largura} px: {r['telas']} telas, {len(r['problemas'])} problema(s)")
            for tela, tipo, detalhe in r["problemas"]:
                print(f"  {tela}: {tipo}{f' ({detalhe})' if detalhe else ''}")
            total += len(r["problemas"])
    finally:
        firefox.fechar()
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
