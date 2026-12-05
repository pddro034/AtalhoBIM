# AtalhoBIM

Extensão pyRevit, em estágio inicial, para reduzir tarefas repetitivas no Revit.

## Conteúdo

- `script.py`: cotagem de paredes retas na vista de planta ativa (**experimental, ainda não testado no Revit**).
- `auditor.py`: auditor de documentação, que lista vistas fora de pranchas, pranchas vazias, marcas de tipo vazias ou repetidas, ambientes com problema e avisos do Revit. Não altera o modelo (**experimental, ainda não testado no Revit**).

## Instalação do botão de cotagem

1. Copie `script.py` para `AtalhoBIM.extension/AtalhoBIM.tab/Documentacao.panel/Cotar.pushbutton/`.
2. No pyRevit, clique em Reload.
3. Teste em uma cópia do projeto.

## Instalação do botão de auditoria

1. Copie `auditor.py` para `AtalhoBIM.extension/AtalhoBIM.tab/Documentacao.panel/Auditar.pushbutton/` e renomeie a cópia para `script.py`.
2. No pyRevit, clique em Reload.
3. Teste em uma cópia do projeto.

## Planos

Organização de pranchas, gerenciamento de vistas, padronização, anotações e novas verificações no auditor.

## Licença

MIT. Veja o arquivo `LICENSE`.
