# Governança

Este documento diz quem decide, quem responde e como o trabalho entra neste repositório. Vale para todos, inclusive
para o responsável. Só Claudio Lelis altera este documento.

## Quem decide

O repositório é público: qualquer pessoa pode ler, fazer fork e propor mudanças por pull request. **A decisão final
sobre o que entra é de Claudio Lelis**, e nada entra sem o seu aceite expresso. Uma proposta pode ser recusada.

## Autoria e responsabilidade

Toda mudança tem uma pessoa responsável, identificada pelo nome no commit. Ela entende o que está enviando, testou e
responde pelas decisões.

Ferramentas de IA podem ser usadas, como qualquer outra ferramenta. Elas não são autoras nem coautoras, porque não
respondem pelo resultado. "Foi a IA que fez" não justifica um erro.

Quem usar IA revisa tudo antes de enviar. Se não souber explicar uma mudança, ela não está pronta.

## Regras de Ouro

Uma regra escrita é um pedido; uma trava é uma garantia. Por isso cada regra diz se existe trava.

### 1. Dados sensíveis nunca entram no repositório
Senhas, tokens, chaves, `.env` e dados pessoais ficam fora do git, das issues e dos resultados.
- **Conferir:** `git status` e `git diff --cached` antes de todo commit.
- **Travas:** `.gitignore` e o bloqueio do GitHub a envios com tokens conhecidos. As duas são parciais.
- **Se acontecer:** revogue o token ou troque a senha **antes** de limpar o histórico.
- Senha de banco local de estudo, sem dado real, não viola a regra.

### 2. Toda mudança nasce de uma issue
Primeiro a issue, depois o trabalho. Branch `N-descricao-curta`, commits com `Refs #N` e pull request com `Closes #N`.
- **Trava:** não há; confere-se no pull request.

### 3. Nada vai direto para a `main`
Todo trabalho é feito na branch da issue e entra por pull request.
- **Travas:** proteção da `main` no GitHub, sem exceção para o dono, e o hook `pre-push`.
  Ative o hook uma vez em cada clone: `git config core.hooksPath .githooks`.
- A única exceção foi o primeiro commit, que criou estas regras.

### 4. Merge só com o aceite expresso do responsável
Sempre com *merge commit*, sem squash e sem rebase, para o histórico mostrar a branch e o aceite.
- **Travas:** só o responsável tem permissão de escrita, e só o *merge commit* está habilitado.

### 5. Todo número tem fonte e método
Cada resultado diz de onde veio o dado, a data em que foi baixado e o comando que o gerou. Os limites vão junto.
Antes de apontar defeito num dado público, confira se o defeito não está na coleta ou no processamento.
- **Trava:** não há; confere-se no pull request.

### 6. Serviços públicos com uso responsável
Poucas requisições, com intervalo entre as tentativas, e sem contornar captcha, login ou limite de acesso.
- **Trava:** não há; confere-se no pull request.
