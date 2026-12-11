import json
import os

PASTA_BLOCO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAMINHO_CONFIGURACAO = os.path.join(PASTA_BLOCO, "live_web_settings.json")

PORTA_PADRAO = 5500
ATUALIZAR_AO_SALVAR_PADRAO = True
ABRIR_NAVEGADOR_PADRAO = True
INTERVALO_VARREDURA_PADRAO = 500
INTERVALOS_VARREDURA = (200, 500, 1000, 2000)


def _inteiro_lido(valor, padrao, minimo, maximo):
    try:
        numero = int(valor)
    except (TypeError, ValueError):
        return padrao
    if not minimo <= numero <= maximo:
        return padrao
    return numero


def _logico_lido(valor, padrao):
    return valor if isinstance(valor, bool) else padrao


class LiveWebConfig:
    def __init__(self, caminho=CAMINHO_CONFIGURACAO):
        self.caminho = caminho
        self.porta = PORTA_PADRAO
        self.atualizar_ao_salvar = ATUALIZAR_AO_SALVAR_PADRAO
        self.abrir_navegador = ABRIR_NAVEGADOR_PADRAO
        self.intervalo_varredura_ms = INTERVALO_VARREDURA_PADRAO

    def carregar(self):
        dados = self._ler()
        self.porta = _inteiro_lido(dados.get("porta"), self.porta, 1, 65535)
        self.atualizar_ao_salvar = _logico_lido(
            dados.get("atualizar_ao_salvar"), self.atualizar_ao_salvar
        )
        self.abrir_navegador = _logico_lido(
            dados.get("abrir_navegador"), self.abrir_navegador
        )
        self.intervalo_varredura_ms = _inteiro_lido(
            dados.get("intervalo_varredura_ms"),
            self.intervalo_varredura_ms,
            100,
            10000,
        )

    def aplicar(self, campos):
        self.porta = int(campos["porta"])
        self.atualizar_ao_salvar = bool(campos["atualizar_ao_salvar"])
        self.abrir_navegador = bool(campos["abrir_navegador"])
        self.intervalo_varredura_ms = int(campos["intervalo_varredura_ms"])
        return self._gravar()

    def _ler(self):
        try:
            with open(self.caminho, encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
        except (OSError, ValueError):
            return {}
        return dados if isinstance(dados, dict) else {}

    def _gravar(self):
        dados = {
            "porta": self.porta,
            "atualizar_ao_salvar": self.atualizar_ao_salvar,
            "abrir_navegador": self.abrir_navegador,
            "intervalo_varredura_ms": self.intervalo_varredura_ms,
        }
        try:
            with open(self.caminho, "w", encoding="utf-8") as arquivo:
                json.dump(dados, arquivo, indent=2, ensure_ascii=False)
        except OSError:
            return False
        return True
