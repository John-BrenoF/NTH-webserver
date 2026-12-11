CAMINHO_EVENTO_DE_RECARGA = "/__nth_live_recarregar"

FIM_DO_CORPO = b"</body>"

SCRIPT_DE_RECARGA = (
    "<script>(function(){var e=new EventSource('"
    + CAMINHO_EVENTO_DE_RECARGA
    + "');e.onmessage=function(t){if(t.data==='reload'){location.reload();}};})();</script>"
).encode("utf-8")


def injetar_recarga(conteudo: bytes) -> bytes:
    indice = conteudo.lower().rfind(FIM_DO_CORPO)
    if indice < 0:
        return conteudo + b"\n" + SCRIPT_DE_RECARGA
    return conteudo[:indice] + SCRIPT_DE_RECARGA + conteudo[indice:]
