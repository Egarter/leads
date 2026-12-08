# leads

Teste de enriquecimento do Radar de Aberturas: valida, na API da Mailgun (v4), os e-mails candidatos dos decisores das 20 contas de maior score.

## Como rodar (Mac)

```
read -s MAILGUN_API_KEY && export MAILGUN_API_KEY   # cole a chave; ela não aparece nem fica no histórico
python3 validar_emails.py
```

Conta na região EU da Mailgun: `export MAILGUN_REGION=eu` antes de rodar.

O script lê `emails-para-validar.csv` e grava `resultado-validacao.csv`, que fica fora do git (`.gitignore`) por conter e-mails de pessoas.

## Resultados possíveis

- `deliverable`: a caixa existe
- `undeliverable`: não existe
- `catch_all`: o domínio aceita qualquer endereço, então não dá para confirmar a pessoa
- `do_not_send`, `unknown`
