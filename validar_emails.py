#!/usr/bin/env python3
"""Valida os e-mails de emails-para-validar.csv na API de validação da Mailgun (v4).

A chave é lida da variável de ambiente MAILGUN_API_KEY e não é gravada em lugar nenhum.
Gera resultado-validacao.csv na mesma pasta. Usa só a biblioteca padrão do Python.

Para conta na região EU da Mailgun:  export MAILGUN_REGION=eu
"""
import base64
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ENTRADA = "emails-para-validar.csv"
SAIDA = "resultado-validacao.csv"

chave = os.environ.get("MAILGUN_API_KEY", "").strip()
if not chave:
    sys.exit("Defina a chave antes:  read -s MAILGUN_API_KEY && export MAILGUN_API_KEY")

base = "https://api.eu.mailgun.net" if os.environ.get("MAILGUN_REGION", "").lower() == "eu" else "https://api.mailgun.net"
auth = "Basic " + base64.b64encode(f"api:{chave}".encode()).decode()

pasta = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(pasta, ENTRADA), newline="", encoding="utf-8") as f:
    linhas = list(csv.DictReader(f))


def validar(email):
    url = f"{base}/v4/address/validate?" + urllib.parse.urlencode({"address": email})
    req = urllib.request.Request(url, headers={"Authorization": auth})
    for tentativa in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r), ""
        except urllib.error.HTTPError as e:
            if e.code == 429:  # limite de requisições: espera e tenta de novo
                time.sleep(2 * (tentativa + 1))
                continue
            corpo = e.read().decode(errors="replace")[:200]
            if e.code in (401, 403):
                sys.exit(f"A Mailgun recusou a chave (HTTP {e.code}): {corpo}\n"
                         "Confira a chave e, se a conta for da região EU, rode:  export MAILGUN_REGION=eu")
            return {}, f"HTTP {e.code}: {corpo}"
        except Exception as e:  # rede, timeout
            erro = str(e)[:200]
            time.sleep(2)
    return {}, f"falhou depois de 4 tentativas: {erro if 'erro' in locals() else '429'}"


campos = ["email", "marca", "pessoa", "padrao", "result", "risk", "reason",
          "is_role_address", "is_disposable_address", "did_you_mean", "erro"]
resultado = []
for i, l in enumerate(linhas, 1):
    dados, erro = validar(l["email"])
    reason = dados.get("reason", "")
    resultado.append({
        **{k: l.get(k, "") for k in ("email", "marca", "pessoa", "padrao")},
        "result": dados.get("result", ""),
        "risk": dados.get("risk", ""),
        "reason": "; ".join(reason) if isinstance(reason, list) else reason,
        "is_role_address": dados.get("is_role_address", ""),
        "is_disposable_address": dados.get("is_disposable_address", ""),
        "did_you_mean": dados.get("did_you_mean") or "",
        "erro": erro,
    })
    print(f"{i:>3}/{len(linhas)}  {l['email']:<42} {dados.get('result', erro)}")
    time.sleep(0.3)

with open(os.path.join(pasta, SAIDA), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=campos)
    w.writeheader()
    w.writerows(resultado)

print(f"\nPronto: {SAIDA} salvo em {pasta}. Anexe esse arquivo na conversa.")
