# CarlosArthurFerraoJrProcessoCivil

Skill do Claude para redigir e revisar peças de processo civil brasileiro: petição inicial, contestação, apelação, agravos, embargos de declaração, REsp, RE, contrarrazões, memoriais e cumprimento de sentença. Gera a peça em DOCX, um checklist pré-protocolo e um JSON para sistemas.

> **A saída é minuta.** Um advogado precisa conferir fatos, prazos, cabimento e cada citação antes de protocolar. O validador não confirma se um precedente existe. Este projeto não presta consultoria jurídica.

## Conteúdo

- `carlosarthurferraojrprocessocivil/`: a skill (instruções, regras por instância, modelos e gerador de DOCX)
- `integracao-api/`: clientes em Python e TypeScript para usar a skill pela API do Claude

O identificador interno fica em minúsculas porque o formato de skills não aceita maiúsculas.

## Instalar

Compacte a pasta `carlosarthurferraojrprocessocivil` em um .zip e envie-o na área de skills do Claude. Para usar em sistemas, veja `integracao-api/README.md`.

Advogado, inscrição na OAB e local não têm valor padrão: são informados a cada peça.

## Sigilo e segurança

- Não publique autos, peças geradas, pedidos reais nem chaves de API, inclusive em issues e pull requests.
- Autos têm dados pessoais e podem estar em segredo de justiça. Avalie a LGPD e o sigilo profissional antes de enviá-los a qualquer serviço.
- Os nomes, números de processo e precedentes dos exemplos são fictícios.
- Achou uma falha de segurança? Avise pelo relato privado de vulnerabilidades do GitHub, se estiver ativo, e não em uma issue pública.

## Base legal

Os dispositivos conferidos no texto oficial, com a data, estão indicados em `carlosarthurferraojrprocessocivil/references/instancias.md`. Os demais precisam de conferência.

## Licença

[MIT](LICENSE): uso, cópia, modificação e redistribuição livres, inclusive comerciais, mantido o aviso de autoria e sem garantia. O nome do projeto identifica o autor da skill; não indica que ele revisou, assinou ou endossou peças geradas por terceiros.
