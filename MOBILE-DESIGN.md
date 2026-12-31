# Folga: decisões de design

Leia antes de mexer na interface. Atualize quando uma decisão mudar.

**O app.** Controle financeiro pessoal, uma pessoa, com contas divididas com mais alguém. Uso no Android, com uma mão, várias vezes ao dia. Pergunta central: quanto ainda posso gastar hoje?
**Plataforma.** Android instalado pelo Chrome. Dados só no aparelho; funciona sem internet.
**Estilo.** Grafite escuro com um laranja só, painéis translúcidos, raposa descansando. Escolha da pessoa, inclusive a saudação com o nome: não trocar por azul nem por tema claro.

## Navegação
- Abas (5): Hoje, Mês, Plano, Guardado, Acerto. Rótulos sempre visíveis.
- Cabeçalho: esconder valores, buscar (Lançamentos), cadastro e ajustes. Nenhum deles vira aba.
- Painéis: lançar gasto, boleto, renda, cartão, meta, dinheiro guardado, importar. Sempre com Cancelar ou Fechar.
- Voltar do Android: fecha o painel; depois volta para Hoje; depois sai.

## Regras visuais
- Letra Inter. Tamanhos: 12 (menu), 14, 16, 20, 28 e o número principal. Pesos 300, 400 e 500.
- Cantos: 16 campos, 24 botões, 28 painéis. Espaços múltiplos de 4.
- Laranja `#d2460f` em botões com texto branco; `#f0602a` em ícones e marcas.
- Toque mínimo de 48 px. Contraste mínimo de 4,5 para texto.
- Uma métrica principal por tela. Listas usam linhas finas, não um cartão por item.

## Comportamento
- Toda ação que apaga ou salva um lançamento oferece Desfazer.
- Deslizar a linha para a esquerda apaga só gasto avulso; parcelado e mensal abrem para editar.
- Vibração só ao salvar, apagar, marcar e errar. Nunca ao navegar.
- Tela vazia diz o que aparece ali e traz o botão que resolve.
- Movimento curto, e desligado quando o celular pede menos animação.

## Regras de cálculo
- O gasto pesa no mês da compra; a fatura só diz quando pagar.
- Só entra a parte de quem usa o app.
- Guardado: base de 252 dias úteis, valor bruto, antes do imposto.

## Divisão com até 3 pessoas

- Lugares fixos `p1`, `p2`, `p3` em `config.geral.pessoas`; renomear não mexe nos lançamentos. Quem já existia é `p1`.
- Lançamento guarda `div: {modo, com, eu, vals, pcts}`. Registros antigos com `parte`/`dela` continuam valendo sem conversão.
- Na divisão igual, os centavos que sobram ficam com quem usa o app.
- Cada pessoa tem acerto próprio. Com uma só pessoa, a tela de acerto continua simples.
- Gasto no cartão de uma pessoa gera dívida só da sua parte; o que os outros devem a ela não entra na conta.
- Não dá para tirar do cadastro alguém que ainda aparece em lançamentos, cartões ou acertos.

## Resumo da semana

- Semana de segunda a domingo. Conta só compras, pela data da compra e só a parte de quem usa; boletos, assinaturas e parcelas antigas ficam de fora (a mesma regra do calendário).
- O aviso "Sua semana fechou" aparece na tela Hoje até ser aberto (`folga-semana` no aparelho). A semana atual fica sempre em "Esta semana".
- Só compara com semanas inteiras já lançadas. Semana em andamento compara com os mesmos dias da anterior.
- 12 ou mais compras no mesmo dia indicam lançamento em lote: some o gráfico por dia e a comparação, e aparece um aviso.
- O que dá para gastar até domingo é uma faixa (80% a 100%), não um número exato, para não virar convite a gastar tudo.
- Um ponto para olhar por semana, nunca uma lista de broncas.

## Avisos do banco e "Para aprovar"

- Só existe no app Android (`android/`), que abre esta mesma página e oferece `window.FolgaAndroid`. No navegador, tudo isso fica escondido.
- O Android só filtra (banco escolhido e texto que fala de dinheiro) e guarda. Quem entende o texto é `leAviso`, na página: dá para corrigir a leitura sem reinstalar.
- Nada entra nas contas sem aprovação. O que não foi entendido aparece como "Não entendi"; o que foi ignorado pode ser visto e trazido de volta.
- Aviso de fatura é ignorado, porque as compras já entram uma a uma. Lançamento igual ou aviso repetido é sinalizado, nunca apagado sozinho.
- O cartão é sugerido pelo nome do banco e aprendido na primeira vez que se confere (`config.geral.meios`).
- O aviso da própria Folga não mostra valores, porque aparece na tela bloqueada.
- Textos já resolvidos somem depois de 30 dias. A chave que assina o app não fica neste repositório.

## Código e testes

- A origem fica em `fonte/`; `python3 fonte/montar.py` gera os arquivos da raiz, que são os publicados. Nunca editar `index.html` da raiz direto.
- `testes/etapa*.py` testam o app montado no Chrome com dados inventados. `testes/retrato.py ANTIGA NOVA` compara o texto de todas as telas e meses entre duas versões. O repositório é público: nenhum dado real entra aqui.

## Virada, reajuste, estorno e acerto

- Na virada, até o dia 15, o app pergunta uma vez se leva a sobra ou a falta. A escolha fica em `config.geral.vira['aaaa-mm']`; com `leva` ligado não pergunta.
- Mudar o valor ou a divisão de uma conta mensal pergunta desde quando vale. `fx: [{de, valor, div, parte}]` guarda os trechos; `ajustes` antigos continuam valendo. Mudar só o nome não pergunta.
- Estorno (`est: [{data, valor}]`) entra negativo no mês e na fatura em que voltou, dividido como a compra. `can` marca a primeira parcela cancelada.
- O acerto abre com o valor inteiro preenchido e aceita uma parte.
- Backup automático regrava um arquivo escolhido pela pessoa. Não grava se restar menos da metade dos dados. Restaurar guarda antes uma cópia em `folga-antes`.

## Conta até o salário, contas do ano e simulador

- `config.geral.conta = {valor, data, pg, px, ac}` guarda o saldo digitado e o que já estava pago naquele momento. O valor do dia não depende dele. Só a linha em "Contas por perto" usa.
- Conta que já estava vencida quando o saldo foi digitado e foi marcada depois conta como paga antes do saldo.
- `rep: 'anual'` se comporta como a mensal, uma vez por ano. Com `sep: 'aaaa-mm'`, a folga separa um pouco por mês até lá, e o mês da conta recebe tudo de volta (`separa`). O último mês leva os centavos da divisão.
- `habito()` é a média do que foi gasto no dia a dia em até 3 meses completos, com pelo menos 2. Entra no simulador e no gráfico da renda, nunca no valor do dia.

## Categorias, fatura e arquivo recebido

- Ao lançar gasto, uma linha só de categorias, da mais usada para a menos usada, que rola para o lado. O nome é opcional: sem ele, usa o da categoria e marca `sn`, e a importação pode trocar pelo nome da fatura.
- `aprende(nome)` devolve a categoria que a pessoa já escolheu para aquele nome. Vale para lançamentos novos e para a importação; os antigos não mudam.
- Na importação, valor negativo é estorno e se liga a uma compra do mesmo cartão. Pagamento de fatura é ignorado. Importar tem Desfazer.
- `config.geral.fats['fat<cartão>-aaaa-mm']` guarda o total cobrado pelo banco. A diferença pode virar um gasto "Não identificado".
- `share_target` recebe CSV ou OFX em `./receber`; o `sw.js` guarda no cache `recebido`, fora da internet, e a tela de importar apaga ao ler.
- Avisos depois de salvar, sem travar: gasto igual no mesmo dia e limite da categoria estourado.

## Relatório completo

- Abre pelos resumos curtos, que continuam iguais. O do mês traz tudo; o da semana, só dias, categorias e compras.
- Gráficos de uma série só, com um destaque laranja. Tocar numa barra mostra o valor na legenda. Todo gráfico tem o número escrito perto.
- "Salvar em PDF" imprime uma cópia clara (`#papel`). Não aparece no app Android, que não imprime.

## Vale alimentação e refeição

- O vale é outra forma de pagamento, em `vales/{id}`, e não um cartão nem o Pix. O gasto nele guarda `meio: <id do vale>`, sai do saldo do vale e fica fora da folga, dos totais do mês, dos limites e da média do dia a dia. Onde esses números aparecem, o vale vem à parte, com "no vale".
- `saldo` é o que a pessoa leu no cartão em `data`. O saldo de hoje soma as recargas e tira os gastos de `data` em diante; `ja` são os gastos do próprio dia que o saldo já contava. Gasto com data anterior não mexe no saldo.
- Recarga todo mês no `dia` (31 cai no último dia dos meses curtos). `acumula: false` zera a sobra a cada recarga. O padrão é acumular.
- `rec` é o último mês de recarga já contado, quando ela caiu antes ou depois do dia. Só se pergunta isso se a recarga estiver a até 5 dias.
- `antes: [{ate, valor, dia, acumula}]` guarda a regra antiga quando a recarga muda depois de já ter caído alguma. Conferir o saldo recomeça a conta e apaga essa história.
- Conferir o saldo oferece lançar a diferença como um gasto só, para quem não anota cada compra.
- Vale não parcela nem se repete. Sem nome nem categoria, o gasto usa Mercado (alimentação) ou Restaurante (refeição).
- Gasto dividido no vale entra no acerto como qualquer outro pagamento de quem usa o app.
- Vale com gastos não se apaga, se encerra (`fim`): a recarga para, ele some do lançamento e os gastos continuam sendo do vale.
