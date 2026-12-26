# Leitor com personalidade

App web que lê textos com vozes naturais. Você define **quem lê** (sexo da voz, idade, entonação, ritmo e intensidade) e marca **como cada trecho deve ser dito** com tags no próprio texto. O botão **Sugerir voz e marcações** analisa o texto e propõe tudo isso para você aprovar.

- **Frontend:** TypeScript puro (sem framework) com Vite
- **Backend:** Cloudflare Worker em TypeScript, que guarda as chaves das APIs e serve o site
- **Motores de voz:** **Voz local** (grátis, gerada no próprio aparelho, sem conta nem chave), OpenAI, ElevenLabs, Google Gemini e a voz do navegador (grátis, para testes)

## Publicar pelo GitHub (sem linha de comando)

O projeto é publicado pelo **Workers Builds** da Cloudflare: você conecta o repositório do GitHub ao Worker uma vez, e a cada push na branch principal a Cloudflare instala as dependências, roda os testes, gera o site e publica. Você não precisa rodar `wrangler` no seu computador.

### 1. Colocar o projeto no GitHub

Crie um repositório (pode ser privado) e envie os arquivos desta pasta. Dois jeitos sem terminal:

- **Pelo site do GitHub:** no repositório novo, **Add file → Upload files**, arraste o conteúdo da pasta e confirme o commit. Não envie `node_modules/`, `dist/` nem `.wrangler/`, se existirem.
- **Pelo GitHub Desktop:** a pasta já é um repositório Git com o primeiro commit. Use **File → Add local repository** e depois **Publish repository**.

Os arquivos que começam com ponto (`.gitignore`, `.node-version`, `.dev.vars.example`) ficam ocultos em alguns sistemas e podem não ir no arrastar. Não tem problema: o deploy funciona sem eles.

### 2. Conectar o repositório na Cloudflare

1. No painel da Cloudflare, abra **Workers & Pages → Create → Import a repository**.
2. Autorize o GitHub (só na primeira vez) e escolha o repositório.
3. Confira os campos:

| Campo | Valor |
|---|---|
| Project name | `leitor-voz` (precisa ser igual ao `name` do `wrangler.jsonc`) |
| Build command | `npm run build` |
| Deploy command | `npx wrangler deploy` |
| Root directory | deixe vazio (ou o nome da pasta, se o projeto estiver dentro de outra) |

4. Clique em **Deploy**. O primeiro build leva um ou dois minutos.

Se o Worker `leitor-voz` já existir, conecte por **Worker → Settings → Builds → Connect**.

### 3. Cadastrar as chaves

Em **Worker → Settings → Variables and Secrets → Add**, crie cada chave com o tipo **Secret**:

| Nome | Para que serve |
|---|---|
| `OPENAI_API_KEY` | Vozes da OpenAI e análise por IA (platform.openai.com → API keys) |
| `ELEVENLABS_API_KEY` | Vozes da ElevenLabs (elevenlabs.io → Developers → API keys) |
| `GEMINI_API_KEY` | Vozes do Gemini e análise por IA (aistudio.google.com → Get API key) |
| `ACCESS_CODE` | Código que o app pede antes de gerar voz. **Recomendado**, para estranhos não gastarem seus créditos |

Todas são opcionais: sem nenhuma, o app funciona com a **Voz local**, a voz do navegador e a análise rápida. As chaves valem assim que são salvas e continuam lá nos próximos deploys.

### 4. Atualizar

Qualquer commit na branch principal (inclusive editando um arquivo direto no site do GitHub) gera um novo deploy. Se o build falhar, por exemplo num teste quebrado, a versão anterior continua no ar e o erro aparece em **Worker → Deployments**. Commits em outras branches geram versões de prévia, sem trocar a que está no ar.

Os modelos de voz e de análise ficam em `wrangler.jsonc` (`OPENAI_TTS_MODEL`, `ELEVENLABS_MODEL`, `GEMINI_TTS_MODEL`, `OPENAI_ANALISE_MODEL`, `GEMINI_ANALISE_MODEL`). Para trocar, edite esse arquivo no GitHub.

## Voz local (sem serviço externo)

A opção **Voz local** gera a fala no próprio navegador, com o mesmo motor do laboratório. Não precisa de conta, chave nem servidor de voz.

- **Primeiro uso:** a voz é baixada uma vez (Santa e Alex: 92 MB; Cadu, Faber e Jeff: 63 MB) e fica guardada no navegador. Depois funciona até sem internet.
- **Ponto de partida:** a voz aprovada no laboratório, "Santa madura". A persona ajusta o resto:

| Persona | Vira |
|---|---|
| Idade | Tom (jovem mais leve, maduro e idoso mais grave) |
| Ritmo | Velocidade e pausas |
| Energia | Quanto as emoções marcadas mudam o volume, e expressividade |
| Entonação | De qual voz vem a entonação e quanto (o timbre não muda) |

- **Ajustes da voz local** (aba Voz, abaixo de "Ajustes finos"): tom, expressividade, pausas, contraste das emoções, ênfase, timbre, vogal final das frases, nitidez do s, pronúncia brasileira e sotaque. Cada controle começa no valor que a persona calcula (marcado "automático"); o que você mexer fica gravado na persona. "Voltar aos valores automáticos" limpa os ajustes manuais.
- **Toca enquanto gera.** Em aparelhos lentos, o app espera juntar fala suficiente para a leitura não ter buracos.
- **Parar leitura** interrompe na hora. No fim, o WAV completo fica no player, em **Baixar** e no histórico.
- Só há vozes masculinas (a feminina foi descartada nos testes).
- A página usa isolamento entre origens (`public/_headers`) para rodar o modelo com várias threads.

## Pronúncia do Brasil (voz local e laboratório)

O gerador de fonemas (espeak-ng, pt-BR) e o modelo de voz às vezes puxam para o português de Portugal. O ajuste **Pronúncia brasileira** (ligado por padrão) corrige isso antes de a voz falar:

| Traço de Portugal | Exemplo | Como fica |
|---|---|---|
| Vogal reduzida antes da tônica | "nâquele", "embârcâção" | "naquele", "embarcação" |
| Vogal escura depois do r | "por-ə-ta", "embar-ə-cação" | "porta", "embarcação" |
| Consoante solta, sem o [i] de apoio | "ritmo", "pneu", "advogado" | "ritchimo", "pineu", "adjivogado" |
| l duro no fim da sílaba | "sol" | "sou" |
| Vogal tônica trocada (lista de exceções) | "contróle", "mólho", "ólho", "zélo", "séca", "sintakse" | "contrôle", "môlho", "ôlho", "zêlo", "sêca", "sintasse"; como verbo, depois de pronome ou de "não", a vogal é aberta: "que ele contróle", "eu mólho", "eu ólho", "eu zélo", "ele séca". Com nome próprio antes ("Maria seca") o verbo ainda sai fechado |
| Tônica oral antes de m, n, nh | "cêna", "sônu", "econômico" (oral) | "cẽna", "sõnu", "econõmico" (anasalada) |
| Hiato desfeito antes da tônica | "ciên-cia", "paciên-cia" | "ci-ên-cia", "pa-ci-ên-cia", "ex-pe-ri-ên-cia" |
| Sem "i" antes do s final da sílaba forte | "trêss", "nóss", "máss", "faz" | "treis", "nóis", "mais", "faiz" |
| Vogal final engolida antes de outra vogal | "process' econômico" | "processu econômico" |
| Conjunção "e" lida como "é" antes de vírgula | "álcool é, numa frase" | "álcool i, numa frase" |
| Preposição "de" com africada | "dji repente" | "dê repente" (sem acento) |
| e final átono muito reduzido (l "dobrado") | "del-les", "naquel-les" | "delis", "naqueli", "responsabilidadis" |
| Vogal de apoio longa no "ks" | "tá-qui-ssi", "fi-ki-sar" | "táksi", "fiksar": o x de "ks" vai sem vogal de apoio (ver "fixar" sem o "ki"); "sintaxe" com o x de "táxi" |
| "taxi" sem acento | "ta-XI" | "táxi" |
| lh como "l" + "i" (l prolongado) | "fil-lio", "mul-lier" (125–200 ms) | "filho", "mulher" com um som só (100–125 ms); "família" continua "li" |
| Meio de palavra longa espremido | "responsab'lidade" | "res-pon-sa-bi-li-dade" (pretônicas marcadas, menos a vizinha da tônica) |
| "mas" antes de vogal ou de l | "máz liga" | "maiz liga" |
| i antes de z, antes da tônica (só Kokoro) | "vésão", "vésita", "résada" | "visão", "visita", "risada" (i claro; a semivogal que o clareia é extracurta, 25 ms, e o "ci"/"vi" fica do tamanho natural) |
| c antes de t com vogal de apoio | "intelé-qui-to", "aspé-qui-to" | "intelec-to", "aspec-to" (c mudo) |
| Advérbio em -mente com acentos demais | "ra-PI-da-mente" | "RA-pida-MEN-te" |
| "ói" da sílaba forte quase fechado em algumas personas (só Kokoro) | "estôico" | "estóico", "heróico", "jóia" (ó aberto em todas as personas; "estoicismo" não muda) |
| "e" que a voz abria em "extremo(s)", "extrema(s)" e "expectativa(s)" (só Kokoro) | "tré-mo", "es-péc-ta-ti-va" | "trê-mo" (e + "i" extracurto), "es-pêc-ta-ti-va" (sem o acento secundário que abria o começo da vogal, e com um apoio extracurto depois do "c": com o "c" fechando a sílaba a voz abria o "e", como no inglês "expect"); "extremamente" e "expectante" não mudam |
| lh ouvido como "i" em todas as palavras com lh (só Kokoro) | "escôias", "trabaio", "fio" | "escôlias", "trabalio", "filio": l audível (com a duração do modelo, sem o "l curto") + i. O som de lh do modelo ([ʎ]) soa como "i", mesmo alongado; na Piper ele continua |
| "vol" da sílaba forte ora aberto, ora fechado, conforme a frase (só Kokoro) | "revólta" em umas frases, "revôlta" em outras | aberto e estável quando a sílaba seguinte tem vogal aberta: "revólta(s)", "vólta(s)", "envólta" (abertura média 478 Hz, contra 368 do "ô"; sílaba com 220 ms, antes 229); "volto", "volte(s)", "voltem" e "revolve(m)" também sempre abertos (pedido); nos outros casos como antes: "revolto", "envolto" |
| "tenho"/"tinha" sem força nem nasal; "torre" aberta no começo da frase | "tenhu", "Tórre alta" | "tẽnho", "tĩnha", "Tôrre alta" |
| "autocontrole", "descontrole" e "-vel" átono final (automóvel, móvel, imóvel; só Kokoro) | "autocontróle", "automóvél" (como em Portugal: "ó" aberto em "-trole" e "é" aberto + l escuro em "-vel") | "autocontrôle", "descontrôle" (como "controle", que já estava corrigido) e "automóveu", com e fechado (na voz Santa, F1 40–60 Hz mais baixo). A tônica "-él" fica aberta ("papel", "hotel"). Conferido sem mudança: "au" como ditongo, "to" com o fechado, "ti" como "tchi" (automotivo, autodidata), "autônomo" com ô nasal, "autor" com o r de cada sotaque |
| Prefixo "auto-" com dois acentos no começo (só Kokoro) | "AU-TÔ-domínio", "AU-TÔ-ridade": o ritmo das pretônicas marcava "au" e "to", e o "to" virava o pico de tom da palavra (+5,7 semitons, acima do "au" com +4,7), como se "auto" fosse outra palavra | "àu-to-do-MÍ-nio": só o "au" leva o acento secundário; o "to" fica abaixo do "au" (+3,1) e o tom segue para a tônica. Vale para autodomínio, autoridade, autocontrole, autoconhecimento etc.; "autônomo" (tônica no "tô") não muda |
| "che" átono de "cheg-" aberto no fim da frase (chegou, chegar, chegada, chegamos, cheguei; só Kokoro) | "ché-gou", como no Nordeste: na sílaba átona a Santa faz o mesmo som para "e" e "é"; no fim da frase e na pergunta o F1 ia a 519–533 Hz, no nível do é tônico | "chê-gou": e + i extracurto (como em "extremo" → "trê"); no app o F1 cai para 412–438 Hz ("Ele chegou?" 533 → 412), abaixo do ê tônico, sem soar "chei" e com a mesma duração. O "gou" já era fechado (igual ao ô de "todo"). E tônico ("chego", "chega", "chegue") não muda |
| "a" final átono depois de d ou t ouvido como "i" (ligada, chegada, tomada, nada, vida, lata, festa, porta, calçada, curtidas; só Kokoro) | "ligadi", "chegadi", "lati": a Santa fazia um [ə] fechado (F1 365–400 Hz no meio da frase, perto do [ɨ]) e, no fim da frase, a vogal quase sumia (25–60 ms), e o ouvido brasileiro completa o d/t solto com "i" | "ligada": [a] do modelo (F1 450–650 Hz, o "a" fraco de SP e do Rio, abaixo do á tônico); antes de "." ou "!" a vogal e o ponto ficam 50% mais longos e a vogal soa 45–210 ms (mediana 110 ms; em "calçada." os 100 ms finais passam de −51/−44 dB para −27/−26 dB). A tônica não muda ("está", "até"), nem "da" e "ta" sem acento, nem -ga/-ca/-sa ("chega", "nunca", "casa"); na pergunta só a vogal muda |
| "a" final engolido antes de crase (ligada à, porta à, nunca à, torcida à, ligada às, ligada àquele) | "ligadji à", "portchi à", "nunqui à": o gerador junta as duas vogais e tira o "a" da palavra ("ligad àː"); com a palavra terminando em consoante, a vogal de apoio do Brasil entrava no lugar (90–130 ms de [i] entre o d e o à em "A ação está ligada à responsabilidade do indivíduo") | "ligada à": a vogal volta e, na voz Kokoro, o à fica sem o acento secundário (com ele a segunda vogal quase sumia, 10 ms). Medido nas mesmas frases como afirmação, pergunta, negação e exclamação: [i] 90–100 → 10–15 ms, [a] 0–5 → 110–170 ms; nas curtas ("Está ligada à rede.", "Nunca à noite.") [i] 90–130 → 0–5 ms. "vai à", "ligado à", "casas à" e "verdade à" (sem vogal engolida) não mudam |
| "desprezo", substantivo, sem artigo antes (só na voz Santa) | "foi desprézo": o gerador lia o verbo ("eu desprézo") e só fechava a vogal depois de artigo | "foi desprêzo". O verbo ("eu desprezo", "não desprezo", "Desprezo a mentira.") fica como estava (`desprezoDaSanta`, em `regras.ts`) |
| r do fim da palavra antes de vogal, no sotaque carioca (só na voz Santa) | "da**rr** o passo": aspirado, como antes de pausa | "da**r** o passo": batido, ligado à vogal seguinte. Antes de pausa ou consoante ("falar.", "falar com") continua aspirado (`ligarR`, em `aplicarSotaque`) |
| porque / por quê / porquê / por que | "porque" saía como em Portugal, "PÓR-ki" (a 1ª sílaba 4–10 dB mais forte e 4–8 semitons mais aguda, o "que" em [i]); "por quê" e "porquê" no fim da frase tinham o "quê" engolido pela descida final (9–15 dB mais fraco que o "por", soando "PÓR-que"); "por que" fazia o "que" em [e] átono ("por kê") | "porque" com a força no "quê" fechado, como no Brasil ("por-QUÊ"): 2ª sílaba +2,6 a +6,3 semitons e −0,9 a −3,7 dB em afirmação, pergunta, frase curta e longa (na negação e na exclamação, com a força da frase na palavra seguinte, −1,6/−1,9 semitom). "por quê"/"porquê" antes de ". ? !": vogal e pontuação 50% mais longas, "quê" a 1,4–4,9 dB do "por" (desce no tom, como manda a afirmação e a pergunta com "por quê"). "por que": "que" átono em [i] ("porki", F1 288–341 Hz). "Porque você foi?" no começo de pergunta é lido como "por que"; "Porque?" sozinho como "por quê?". Só Kokoro no alongamento; as outras regras valem para as duas vozes |
| Fim da frase curto quando a entonação vem da Santa espanhola (Locução, Conversa, Dramática, Lúdica; só Kokoro) | Com a Santa e a entonação da Santa espanhola (em_santa), o alongamento de 50% do fim da frase quase não pegava: "ligada." com 35 ms de vogal final (mediana; 110 ms com Michael) e o "quê" de "por quê." 10–11 dB abaixo do "por". No app, persona Locutor de rádio: "quê" −3 a −8 dB do "por" em "Não sei por quê.", "Eu quero saber o porquê.", "Ninguém sabe por quê." | Com essa entonação, vogal e pontuação dobram: "ligada." 65 ms de vogal final; no app (Locutor de rádio) o "quê" fica de −0,1 a +7 dB do "por", como nas personas Professor de dança e Contadora de histórias (+0,7 a +5,2 dB) |

- **Nitidez do s** (padrão 100%, só na voz Kokoro): o s desta voz sai entre "s" e "ch" ("pro-ché-ssu"), com energia demais em 2,2–4,5 kHz. Um filtro que age só nos trechos de s tira esse chiado; o "ch" e o "j" não mudam.
- **Duração do l** (padrão curto, só na voz Kokoro): curto (25 ms), normal (50 ms, como o modelo faz) ou longo (75 ms), no l do começo da sílaba ("li-mites", "de-les"). O curto tira a sensação de l esticado. O modelo calcula a duração de cada som como previsão ÷ velocidade; ao carregar, o app troca 2 bytes da declaração da velocidade para ela aceitar um valor por som (com um valor só, o áudio é idêntico ao original). A troca só acontece se o arquivo baixado for exatamente o esperado. O modelo trabalha em passos de 25 ms, por isso são três posições.
- **Sopro do t** (padrão −10 dB, só na voz Kokoro): a voz começa o "u" e o "o" depois do t com um chiado agudo (o "too" do inglês), que soa como sopro. O controle abaixa a faixa de 1,5 a 6 kHz de 25 ms antes do t até 50 ms depois do início da vogal: 100% em "tu", 80% em "to", 50% em "tó", 35% no "-to" do fim. Os pesos vêm da diferença medida contra as vozes treinadas em português; com −10 dB o "tu" da Santa chega ao nível delas (−33 dB contra −34). Para achar cada t, o app acrescenta ao modelo, ao carregar, uma saída com a duração de cada som (34 bytes no fim do arquivo; nada do que existe muda).
- **Pronúncias personalizadas** (por persona): uma palavra por linha, no formato `palavra = como falar`. O acento escolhe a vogal e a sílaba forte (ó e é abertas, ô e ê fechadas): `estoico = estóico`, `Roraima = Rorâima`. Vale mais que a lista de exceções do projeto, aparece como "pronúncia personalizada" na lista de trechos e não é apagado pelo botão "Voltar aos valores automáticos".
- **Vogal final das frases** (padrão +6 dB, só na parte grave: o sopro agudo do fim, como em "mudou", não é aumentado). O modelo costuma sussurrar a última vogal átona da frase ("vent'", "noit'", "med'"), como em Portugal. Medido: no narrador brasileiro de referência, os 200 ms finais ficam 5 dB abaixo do resto da frase; na voz, 16 dB. O reforço sobe o volume desse final, com rampa suave. Ajustável de 0 a 10 dB no laboratório.
- A lista de exceções fica em `src/lab/regras.ts` (`EXCECOES_BR`). Para corrigir outra palavra, acrescente a forma escrita com o acento da pronúncia brasileira.
- **Sotaque:** no app, escreva "paulistano" ou "carioca" no campo **Idioma e sotaque** da persona. Paulistano: r batido ("porta", "falar"). Carioca: s chiado e r aspirado ("mesmo", "porta"). Sem isso, o sotaque é neutro.
- **Vogais átonas** no lado â ê ô reduzem as vogais antes da tônica, como em Portugal; as predefinições usam 0.
- No laboratório, cada trecho gerado mostra quais traços foram corrigidos.
- **Conferido sem mudança (voz Santa):**
  - "extremo", "extrema", "extremamente" e "ex-"/"es-" antes de consoante (exterior, explicar, expressão, extra, sexta, experiência): "es-" no neutro e no paulistano, "esh-" no carioca, nunca o "aish-"/"ish-" de Lisboa. Na rodada seguinte, a pedido, o "tre" de "extremo(s)" e o "pec" de "expectativa(s)" foram fechados ainda mais (ver a tabela de correções).
  - "prudência" e as terminadas em "-ência" (ciência, paciência, consciência, residência, influência, frequência, violência, evidência, existência, emergência, sequência): "d" firme (em Portugal fica suave, quase "dh"), ê fechado e nasal com um leve "i" ("dẽincia") e final "-ssia". Sem o leve "i" a vogal abre para o lado do "é", por isso fica como está.
  - Na fala corrida de SP e do Rio o "es-"/"ex-" inicial costuma virar "is-" ("istremo", "iscola"). O padrão mantém a leitura cuidada ("es-"); para usar o "is-" numa persona, escreva em **Pronúncias personalizadas**, por exemplo `extremo = istremo`.

## Tipos de frase: afirmação, negação, exclamação e pergunta

O app reconhece sozinho a pergunta de sim/não (pelo "?", em qualquer tamanho, inclusive as negativas: "Você não vai?", "Ninguém veio?", "…não é?", "?!") e a separa da pergunta com quem/onde/por que, que no Brasil desce no fim e fica como o modelo faz. Afirmação, negação e exclamação vão para a voz com o ponto final ou o "!"; frase sem pontuação recebe ponto final e sai idêntica à afirmação. Na voz Santa, a exclamação tem tratamento próprio (ver "Exclamação na voz Santa: fim enérgico"). Negação e afirmação têm a mesma entonação em SP e no Rio (a diferença está na palavra): o "não" antes do verbo sai fraco ("Eu não sei", "Ele não chegou") e sozinho ou no fim sai forte ("Não!", "Não sei não").

A forma de dizer vem da voz que empresta a entonação à persona. Puck (persona padrão, Didática, e Lúdica) e Fenrir (Locução) punham o ponto mais agudo nas primeiras palavras: em 24 frases medidas no app (6 tipos × curta, média e longa), afirmações e negações médias e longas tinham o pico em 5–14% da frase ("EU vou com você amanhã", "A reunião foi cancelada", som de quem desafia), as exclamações saíam iguais às afirmações (fim 3 a 8 semitons abaixo) e "Quem veio?" tinha o pico no "Quem". Agora Didática usa Michael (a mesma voz da Santa madura aprovada) e Lúdica e Locução usam Santa (inglês), que mantém a energia (ritmo e faixa de tom iguais aos de antes). Medido no app com a persona padrão: pico em 37–66% nas afirmações e negações (como na Santa madura, 35–76%; "Eu nunca fui àquele restaurante" mantém o pico no "nunca", natural na negação), exclamações médias e longas terminando no nível da frase (−0,7 e −1,0 semitom, contra −8,1 e −3,1 antes), "Quem veio?" com o pico no "veio", perguntas de sim/não subindo no fim como antes (alto da tônica final de +2,4 a +6,6 semitons sobre a mediana). A fala ficou 2–5% mais lenta, com pausas um pouco maiores nas vírgulas e nos dois-pontos. A queda funda no fim das frases curtas (9 a 12 semitons) é do modelo e aparece também na Santa madura; ficou como está.

## Fim das afirmações que não fecha (enumerações)

Em "Como a reputação, os bens, os cargos e até mesmo o corpo." a voz usava o tom de lista que continua: o "pʊ" final de "corpo" saía sussurrado e o último tom que se ouvia era o "COR" agudo (+0,9 semitom sobre a mediana da frase; mais grave no fim: 89 Hz, contra 56–70 Hz nas outras afirmações do trecho), e a frase soava inacabada. Com 1 item ("os cargos e até mesmo o corpo.") a mesma frase fechava; tirar o "como", as vírgulas, pôr um verbo depois da lista ou trocar o vetor de estilo não mudava nada.

Quando o fim que se ouve de uma afirmação (".", ou sem pontuação) fica a menos de 1,5 semitom abaixo da mediana, o app gera a frase de novo com o ponto final 50% mais longo; a voz então faz a última sílaba com voz e grave. A versão nova só fica se o fim descer pelo menos 3 semitons e terminar pelo menos 5 abaixo da mediana; senão fica a original. Medido no app: "…até mesmo o corpo." termina em 62 Hz (−11,9 semitons), como as outras; nas frases de teste também fecharam "Eu sei.", "Não vou.", "Ele não chegou a tempo para a reunião." e "Ele disse você.". As 20 frases de referência e as outras 7 frases do trecho saem iguais. Corrigir o tom depois (PSOLA) foi testado e descartado: o tom de lista não se separa do fim alto natural de outras frases ("expectaTIvas", 4 das 20 referências mudavam) e a descida aplicada no fim rouco deixava saltos de tom.

## Enumeração solta lida junto com a frase anterior

"Do outro, situa acontecimentos e condições que não estão sob nosso domínio. Como a reputação, os bens, os cargos e até mesmo o corpo.": lida sozinha, depois do ponto, a lista saía com o tom de enumeração, mais aguda e mais reta que a frase anterior (no app: 123 Hz e 7,4 semitons de variação, contra 118 Hz e 10,6). Abrir a melodia depois (PSOLA), gerar a lista depois da frase anterior e cortar, ou gerá-la em pedaços nas vírgulas foram testados e descartados (agudos mais altos e estalos; 129 Hz; 23% mais lenta e picada).

Agora uma frase que é só uma lista introduzida por "Como" ou "Tais como", sem verbo, é lida junto com a frase anterior do mesmo parágrafo, como se houvesse vírgula no lugar do ponto (o texto na tela não muda). Medido no app: as duas metades saem com a mesma melodia (123/121 Hz, 8,8/9,6 semitons), idênticas ao texto escrito com vírgula. Na dúvida, não junta: qualquer palavra com cara de verbo ("Como a vida é bela.", "Como o professor disse…", "Como eles chegaram cedo…"), pergunta, exclamação, frase anterior terminada em "!" / "?" / "…" ou linha nova no meio deixam tudo como está. As 20 frases de referência e as outras frases do trecho saem iguais.

### Lista nas linhas de baixo de uma linha terminada em ":"

"Epicteto coloca de um lado:" e, na linha de baixo, "nossos julgamentos, impulsos, desejos e aversões."; ou um item por linha ("- a reputação;", "- os bens;", "• o corpo"). A quebra de linha separava tudo: pausa de ~1,1 s entre as linhas e cada item com tom de frase solta (no app, "a reputação" sozinha com 124 Hz e 13,9 semitons de variação, "os bens" terminando em 85 Hz). Agora a linha terminada em ":" e a lista de baixo são lidas como uma frase só (itens sem pontuação ganham vírgula entre eles). Para numa linha em branco, numa linha com verbo, pergunta ou exclamação ("Ele disse:" / "Vou embora amanhã." continua separado; "Atenção:" / "Não saia de casa." também), e depois do item que termina em ponto. Item é a linha com marcador ("- ", "– ", "• "), começada por artigo ou determinante, ou com várias coisas separadas por vírgula, "e" ou "ou". Medido no app com o exemplo de 7 linhas: 2 frases em vez de 7, com melodia parecida (115/120 Hz, 11,6/11,1 semitons) e as duas fechando (56/57 Hz); 13,7 s em vez de 19,5 s. Dentro da mesma linha, ":" e ";" já não separam frases e a lista depois deles já saía com a mesma melodia (diferença até 0,8 semitom). As 20 frases de referência e o trecho de Epicteto saem iguais.

### Lista lida em partes, com o mesmo volume, e a marcação [lista]

Lida junto numa frase só, a lista virava o fim de uma frase longa, e o modelo descia o tom item a item:
- em "Epicteto coloca de um lado: nossos julgamentos; os impulsos; os desejos; as aversões." os itens saíam a 141, 117, 114 e 105 Hz;
- o último saía 2,4 dB mais baixo e com a voz áspera, na faixa grave em que a voz Santa perde firmeza;
- no app, os itens ficavam 3 semitons abaixo das mesmas palavras em frases comuns (123 contra 146 Hz).

Agora cada parte da lista é gerada junto com a anterior e a seguinte, e só ela é recortada, no silêncio da pontuação ("janela deslizante", `src/lab/lista.ts`). Assim ela mantém o tom de lista que continua sem carregar a descida da frase longa. Depois, o volume das partes é igualado ao nível mediano delas (sobe até 4 dB, desce até 2 dB). Se a última parte não fechar a afirmação, só a última janela é refeita com o ponto final mais longo.

Quando vale:
- na enumeração solta juntada à frase anterior;
- na lista em linhas depois de ":";
- na lista na mesma linha depois de ":" (pelo menos uma vírgula, sem verbo, pergunta ou exclamação);
- no trecho marcado `[lista] … [/lista]`, que é lido como lista mesmo quando a detecção não reconheceria (um item por linha ou separados por ";" ou ponto; marcadores "- ", "•", "1.", "a)" saem; depois de uma linha com ":" junta com ela).

A frase antes da lista não é dividida. Perguntas, a voz Piper e o estilo suspense leem a frase inteira.

Medido no app (10 itens em 3 listas):
- tom médio dos itens: 123 → 133 Hz (frases comuns: 146);
- voz menos áspera: harmônicos/ruído 6,5 → 7,4 (frases comuns: 8,0);
- "os bens", "os cargos", "o corpo": 111/100/106 → 130/138/143 Hz;
- "os cargos": −5,5 → −0,5 dB.

A duração é a mesma (6,15 → 6,22 s; 9,22 → 9,18 s), mas a lista leva 2 a 3 vezes mais tempo para gerar. As 20 frases de referência e as 29 frases curtas de teste saem idênticas byte a byte.

A detecção de verbo pela terminação passou a reconhecer como substantivo "-ência", "-ância", "-ória", "família" (acento antes de -ia/-io) e "-agem"/"-ugem" longos ("coragem", "viagem").

## A mesma palavra com o mesmo som em frases curtas e longas

O Kokoro calcula cada som olhando a frase inteira, e fala sequências curtas de outro jeito. Medido com a mesma frase final ("…ele disse X."), mudando só o que vem antes: nas frases curtas (até ~50 sons do modelo, umas 8 palavras) as vogais de "mesmo", "você", "chegou" e "sempre" abriam 100–150 Hz ("mésmo", "vocé"; F1 504/554/531/464 Hz contra 363/452/398/327 numa frase média) e a sílaba forte de "verdade" e "autodomínio" ficava 5–11 semitons mais alta; as frases médias e longas eram estáveis entre si. O texto que vai para a voz já era o mesmo em qualquer tamanho (muda só conforme a posição e a palavra seguinte, como na fala: "depois_e" → z). A voz também tem um vetor de estilo por tamanho de frase, mas fixá-lo não mudava as vogais.

Agora a frase curta é gerada duas vezes: depois de uma frase fixa de contexto ("Ontem à tarde, depois da aula.", cortada no silêncio do ponto, −45 a −65 dB, sem tocar o começo da frase) e sozinha. Os sons vêm da primeira (como numa frase média) e o contorno de tom vem da segunda, som a som pelas durações do modelo: só a voz passa para o novo tom (consoantes surdas e a voz rouca do fim ficam como estão, deslocamento mediano 1,7 semitom). Sem o tom da frase sozinha, a frase curta descia desde a primeira palavra (pico em 19% da frase, a entonação de "desafio"). A pontuação de cada frase continua decidindo a entonação: perguntas de sim/não sobem no fim, afirmações e negações descem, exclamações terminam mais altas. Medido no app: em "Ele disse X." a palavra ficou a 0,5–2,3 semitons da frase média (antes 2,1–3,7) e com o timbre tão perto dela quanto na frase longa; a palavra sozinha ("Mesmo.", que é começo e fim de frase ao mesmo tempo) ficou a 1,2–4,0 semitons (antes 4,0–6,2). As 20 frases de referência (todas com mais de 50 sons) saem idênticas. A contagem no pulso não usa o contexto, e sem as durações do modelo a frase curta é gerada sozinha, como antes.

### Tom sem degraus nas palavras ("treinar", "prudência", "técnica")

Em frases curtas, palavras como "prudência" pareciam desafinar: a nota "quebrava" no meio da vogal. Medido no app, a causa estava na cópia do tom da frase sozinha, e não na pronúncia. Ela só refazia a voz clara (clareza ≥ 0,7 da tônica em diante), e a clareza do "ên" nasal oscila em torno desse limiar. A mesma vogal ligava e desligava a cópia, com degraus de 2,5 semitons em cada borda (138 → 104 Hz em 5 ms em "Treinar exige técnica e prudência.").

Agora:
- da tônica em diante, o primeiro trecho pouco claro (abaixo de 0,55) desliga a cópia até o fim daquele trecho com voz. A voz rouca do fim continua protegida e "Você." continua descendo;
- antes de cada trecho que não é refeito, o deslocamento vai a zero aos poucos (40 ms);
- o tom da frase sozinha só serve de referência onde é claro (≥ 0,45), e um quadro medido errado não puxa a média (mediana de 5 quadros).

Também mudou o recorte do PSOLA: descendo o tom, ele fica com no máximo dois períodos do original. Com dois períodos do tom novo, entravam vários pulsos da voz num recorte só, e o começo de "Isso é prudência?" saía com um chiado a 227–244 Hz.

Medido em 17 frases curtas (as 10 com as três palavras, mais "Você.", "Você mesmo.", "É verdade.", "Não é verdade.", "O desafio é grande." e perguntas), no áudio exato do app:
- saltos de mais de 3 semitons entre quadros de 5 ms: 5 → 0;
- tremor do tom: 0,86 → 0,74;
- o quanto o tom segue a frase sozinha ficou igual (2,1 semitons em média).

No app, "prudência" perdeu os saltos de 4,6–4,7 semitons, e o pico de "Isso é prudência?" baixou de 216 para cerca de 185 Hz. As 20 frases de referência (todas com mais de 50 sons) saem idênticas byte a byte.

### Saída da sílaba tônica sem degrau ("técnica", "dominar", "prudência", "artesão")

A cópia do tom da frase sozinha deixa de refazer a voz quando ela fica rouca depois da tônica, e o deslocamento vai a zero aos poucos antes disso. A rampa só começava no sinal de acento. Mas a vogal tônica já soa durante esse sinal, e a rampa ficava espremida em 2 ou 3 quadros: a nota da tônica despencava no meio da vogal ("técnica": 158 → 126 Hz em 10 ms). Agora a rampa pode começar antes do acento. As consoantes antes da tônica continuam sem rampa, e na pergunta a rampa fica como era: a subida da pergunta refaz a tônica logo depois, e com a rampa nova ela caía na sílaba seguinte em "Isso é verdade?".

Medido no app, em 29 frases curtas (as quatro palavras, "treinar", afirmações curtas e perguntas):
- maior salto de nota por frase: 6,88 → 6,19 semitons em média;
- saltos de mais de 2,5 semitons entre quadros de 5 ms: 12 → 10;
- "É verdade.": 11,7 → 4,0 semitons;
- "Ele quer dominar.": 8,6 → 8,0 semitons;
- "A prudência é rara.": degrau no fim de 6,8 → 3,7 semitons;
- as perguntas saem idênticas.

As 20 frases de referência saem idênticas byte a byte.

Os saltos de nota que o próprio modelo faz entre as sílabas (o "serrote" de "artesão": cada sílaba cai e a seguinte recomeça mais alto) continuam, e a cópia de tom também os traz da frase sozinha.

### Fim das afirmações e limite da cópia de tom ("agir", "dominar", "prudência", "sozinho")

Gerada sozinha, a frase curta sobe na última sílaba forte, e a cópia de tom levava essa subida para o app. A sílaba subia e despencava nela mesma: "É preciso a-GIR" ia de 97 a 134 e depois a 85 Hz. Numa afirmação do Brasil a última sílaba forte fica baixa ou descendo, como na versão gerada com contexto (97 → 92 Hz).

Agora:
- **Fim das afirmações:** a última palavra forte fica com o tom da versão com contexto. A cópia para num ponto sem voz entre 3 sons antes do acento e o acento; se não houver, no som antes do acento. Até lá o deslocamento vai a zero em 60 ms. Nas perguntas a cópia continua, porque a subida da pergunta refaz o fim.
- **Limite de subida:** a cópia sobe no máximo 2 semitons. A frase sozinha levantava a sílaba forte do meio: em "é preciso dominar o medo", o "NAR" ia de 117 a 147 Hz.

Medido no app, em 26 frases curtas que mudaram:
- saltos de nota de mais de 4 semitons entre sílabas: 53 → 43;
- maior salto por frase: 6,2 → 5,6 semitons;
- tremor do tom: 0,73 → 0,62;
- "Treinar exige técnica e prudência.": 14,7 → 5,8 semitons;
- "É preciso treinar.": 9,0 → 5,4;
- "Ele é um artesão.": 8,9 → 4,5.

As 20 frases de referência e as listas saem iguais.

### "sozinho" com o ó aberto

O gerador escreve "sozinho" com o "o" fechado e acento secundário, e o modelo o fazia quase "u" ("suzinho"). Pela primeira formante (F1), que mede a abertura da vogal, ele saía com 398 Hz, entre o "u" de "tudo" (261–307) e o "ô" de "todos" (469–504). Agora "sozinho(s)" e "sozinha(s)" saem com o "ó" aberto de "só", como em São Paulo e no Rio: 524 Hz, contra 546 no "ó" de "só".

### "expectativas" com o "ê" fechado e o "c" solto

Mesmo sem o acento secundário, "expectativas" ainda soava "expéctativas" na Santa. Os fonemas estavam certos (`ˌespektaʧˈivæs`); quem abria o "e" era a voz, com o "c" fechando a sílaba "pec" (a sequência do inglês "expect", com "é" aberto). Numa escala entre o "e" fechado de "resultado" (0) e o "é" de "eram" (1), ele ficava em 0,69; nas seis vozes do Phonon, treinadas no Brasil, de 0,15 a 0,44. Tirar o "c" fechava o "e" (0,36), mas virava "espetativas".

Agora o "c" ganha um apoio extracurto ("expek(i)tativas"), que o tira do fim da sílaba: 0,16, sem vogal audível entre o "c" e o "t". Outras saídas testadas fechavam o "e" mas prendiam o "c" em parte das vezes, e se ouvia "expe-tativas": o "i" reduzido no lugar do "e" (soltura do "c" de 1 a 31 dB, conforme a frase), o acento secundário em "pec" (2 a 32 dB) e o "c" mais longo (5 a 38 dB). Com o apoio, o "c" solta 31 a 39 dB acima do silêncio em todas as ocorrências medidas, como as vozes do Phonon (22 a 34 dB). No app, em 4 frases: F1 do "e" de 422 para 385 Hz em média (F2 de 1.708 para 1.771 Hz, o lado do "ê"), e o "c" solto em todas (34 a 40 dB); em "Não crie expectativas sobre o resultado" ele estava preso (1,3 dB) e passou a soltar. Só "expectativa(s)" muda: em "expectante" o mesmo apoio prendeu o "c" numa das ocorrências, e "espectador", "perspectiva" e "respectivo" já tinham o "e" fechado.

### "fixar" sem o "ki"

Depois de p, b, k, g, f e v sem vogal (como em "pneu" ou "objetivo") o app põe uma vogal de apoio curta, como se fala no Brasil. No x com som de "ks" ela atrapalhava: antes da sílaba forte, ou depois de um "i", o modelo esticava a vogal curta até virar uma sílaba inteira, e "fixar" soava "fi-ki-sar" (50–65 ms de [i] entre o k e o s, quase o mesmo que o [i] cheio, 55–80 ms). Agora o k antes do s vai sem a vogal de apoio: "fixar", "fixo", "fixação", "axila", "convicção", "táxi", "boxe", "sintaxe". O k continua audível (a explosão antes do s fica 8 a 13 dB acima do silêncio) e "táxi" e "boxe" quase não mudam, porque ali o apoio já saía com só 20–28 ms. As outras consoantes continuam com o apoio ("técnica", "pneu", "objetivo", "absoluto"). Medido no app em três frases com "fixar": a vogal entre o k e o s caiu de 30–45 ms para nenhuma, e o trecho do k ao s ficou 50–55 ms mais curto; em "fixo", "fixação", "convicção" e "táxi" ele encurtou 20–55 ms.

### "estoico" com o "ó" aberto até o fim

"estoico", "heroico", "paranoico" e "lençóis" (o "ói" forte antes de consoante) já eram escritos como "ó" meio longo + "i" extracurto, mas ainda soavam "estôico" na Santa: a voz adianta o som de cada símbolo, então o "ó" tocava no lugar do acento e o tempo dado a ele ia quase todo para a passagem até o "i". Em "conteúdos estoicos" o ditongo durava 130 ms, começava com a boca no nível do "o" fechado de "você" e só ficava 80 ms aberto; nas vozes do Phonon, 215–230 ms, com 115–170 ms aberto. Agora um "á" de fundo extracurto entre o "ó" e o "i" segura a boca aberta. No app, nessa frase: 150 ms de ditongo, aberto desde o começo e por 120 ms, pico da abertura (F1) de 531 para 588 Hz. Em "Ele é estoico." e "O filósofo estoico ensinava a calma.", o tempo aberto passou de 15 e 5 ms para 60 e 65 ms. "estoicismo" (sem força no "oi"), "joia" e "herói" (o "ói" sem consoante depois) não mudam.

Na voz Santa, "estoico", "estoica", "estoicos" e "estoicas" chegaram a ficar com o som único do modelo para o "ói", sem essa montagem (escolha de ouvido em 14/12/2026). Medido depois no app, nas personas Professor de dança, Locutor de rádio e Contadora de histórias, em 5 frases: o "ó" ficava quase sempre fechado ("estôicos"). Numa escala de 0 ("ôi") a 1 ("ó"), medida no começo do ditongo, a mediana era +0,01, e só 2 das 15 gravações passavam de 0,5. Os plurais e o feminino ficavam perto de 0. Desde 19/12/2026 a Santa usa a mesma montagem das outras vozes e de "heroico" e "joia": mediana +0,83 (de +0,59 a +1,10), com o "ó" aberto nas 15 e o ditongo de 100 para 175 ms. "estoicismo" continua com o "oi" fechado. Com a pronúncia brasileira em 0, a regra não roda e o "ói" fica com o som único do modelo, como em "heroico" e "joia".

### Fim sem chiado ("canetax")

Nas frases que terminam em vogal depois de t ou d ("caneta", "vida", "bonita", "colheita"), o app alonga o "a" final para a frase não acabar seca. Só que a voz adianta o som: o "a" sai no tempo do t, e o tempo esticado do próprio "a" saía só com sopro, 180–250 ms de chiado em torno de 6 kHz, no volume da vogal ("canetax"). O mesmo acontece, mais curto, quando o fecho da afirmação alonga o ponto final. Agora, só nesses fins alongados, o chiado é procurado depois da última vogal e a faixa acima de 1,5 kHz cai 40 dB a partir dele; a vogal, a consoante antes dela e a duração não mudam. No app: o agudo depois do "a" de "caneta" caiu de +1 a +5 dB (em relação à vogal) para cerca de −35 dB. Em "isso", "caixa", "chefe" e "mesa" o s, o ch, o f e o z vêm antes da última vogal e ficam fora da busca. Com o chiado fora, o reforço da vogal final cai sobre o "a" (e não sobre o sopro), e "Caneta." sozinha passa a ganhar o fecho da afirmação. Controle no laboratório: "Chiado do fim" (Kokoro).

## Subida da pergunta

O Kokoro termina toda frase descendo, com "?" ou sem: medido na voz Santa, "Ele chegou?" e "Ele chegou." caem os mesmos ~10 semitons no fim, e a pergunta soa como afirmação. Nenhum sinal de pontuação nem as setas de entonação do modelo (↗, ↘) mudam isso.

Em São Paulo e no Rio, a pergunta de sim/não sobe na última sílaba forte e desce nas sílabas depois dela ("Ele che-GOU↗?", "Você gosta de MÚ↗-si↘-ca?"). Em Portugal a tônica fica baixa e só o finalzinho sobe. Pergunta com "o que", "quem", "onde", "quando", "como", "por que", "qual", "quanto" desce no fim nos dois países e fica como o modelo faz.

Na voz local (Kokoro), depois de gerar uma pergunta de sim/não o app refaz o tom do fim da frase (`src/lab/entonacao.ts`): da última tônica em diante o tom vai até a mediana da frase + o valor do controle **Subida da pergunta** (limite padrão +8 semitons) e, nas sílabas depois dela, desce até a mediana. A duração e o timbre não mudam: cada ciclo da voz é recortado e sobreposto mais junto (PSOLA, o método do Praat). O áudio antes da tônica fica idêntico; a harmonicidade (HNR) do trecho mudado fica igual ou acima da original. Medido no app: "Ele chegou?" terminava −9,9 semitons abaixo da mediana e passa a terminar em +0,4; "A reunião foi cancelada?", de −9,2 para +2,2. Palavra oxítona no fim ("chegou", "amanhã"): o modelo derruba o "GOU" de 150 para ~70 Hz (fim rouco de afirmação); a subida chega ao alto aos 70% da sílaba e fica lá, com até 20 semitons de deslocamento, e o fim da voz é o do trecho contínuo que vem da tônica (um quadro solto de ruído depois dele não conta). "Ele chegou?" passa a subir de −3 para +3 semitons no "chegou" (fim em 174 Hz; o modelo sozinho terminava em ~70 Hz). "chegou" em si já estava no padrão brasileiro: "che" com ê fechado (F1 ~306 Hz, igual ao ê tônico de "chego"; o "e" engolido de Portugal, "ch'gô", mede 235 Hz) e "ou" como ditongo (de "o" para "u"). Frases curtas, médias e longas (verificado com 41 frases, que viraram teste):
- Pergunta com "o que/quem/onde/quando/qual/quanto/por que" depois de uma introdução ("E aí, quem paga?", "Mas, afinal, o que aconteceu?", "Considerando os prazos, o orçamento e a equipe, quando fica pronto?"): vale o último trecho entre vírgulas, e ela desce. Antes só o começo da frase era olhado e essas perguntas subiam. "Quando ele chegar, você me avisa?" continua subindo: "quando" abre uma oração comum e a pergunta é "você me avisa?". "?!" e "?…" também contam como pergunta.
- Frase longa: a voz desce ao longo da frase e a última palavra sai rouca, abaixo de 70 Hz e sem tom definido ("...que ela guarda?": nem o Praat acha o tom). O tom passa a ser medido até 50 Hz, e cada ciclo da voz é colocado no espaçamento do tom desejado (não no do original): até o trecho rouco sai com tom definido. Medido no app: "...chegar a tempo para o jantar?" terminava 4,8 semitons abaixo da mediana e passa a terminar 3,7 acima; "...que ela guarda?", de −2,2 para +0,7 (pico +4,9).
- Pausas de consoante dentro da palavra (o "g" de "chegou", o "dj" de "verdade", até 100 ms) não são mais tomadas como fim da voz.
Formato da frase inteira (nova verificação): mesmo com o fim levantado, o pico final ficava abaixo do começo (o modelo faz toda frase como afirmação: começa agudo e vai descendo), até 7 semitons abaixo em frase longa, e o ouvido ainda escutava afirmação. Na pergunta de sim/não de São Paulo e do Rio a subida final é o ponto mais agudo da frase. Agora, só nas perguntas de sim/não:
- antes da última tônica, 70% da descida ao longo da frase é desfeita e os picos ficam com metade da distância até a mediana (começo mais contido);
- a subida vai até a mediana + o valor do controle (padrão agora +8) e pelo menos 4 semitons acima do maior pico anterior;
- o tom passa por correção de oitava (comparado com o Praat, 4–5% dos quadros saíam com o dobro ou a metade do tom; agora menos de 3%, e nenhum nas frases curtas) e o ajuste antes da tônica é suavizado em ±50 ms (sem saltos: a contagem de saltos de mais de 4 semitons fica igual à do original);
- no fim rouco, onde os ciclos da voz são irregulares, é usado o ciclo claro mais próximo (até 150 ms antes).
Medido no app (pico final − pico do começo, em semitons): "Vem?" +10,7; "Chegou?" +6,4; "Ele já chegou do trabalho?" +3,9; "Você sabe onde ele mora?" +2,7 (antes −1,6); "A reunião foi cancelada?" +2,6 (antes −0,7); "...chegar a tempo para o jantar?" +1,0 (antes −6,8); "...que ela guarda?" +3,3 (antes −4,4). A harmonicidade fica igual ou acima da original. Afirmações e perguntas com "o que/quem/onde" não mudam.
Personalidade da voz (verificação com e sem a subida, nas personas padrão, Contadora de histórias e Locutor de rádio): a versão anterior mantinha o timbre (MFCC 0,9998–0,9999, formantes ±35 Hz, duração e volume iguais), mas descaracterizava a pergunta: a faixa de tom no corpo da frase caía pela metade (8,8 → 5,5 st na padrão; 10,9 → 6,1 no Locutor), o tom médio subia até 3,6 st e a voz ficava lisa demais (jitter 3,5% → 2,2%). Agora:
- antes da tônica só os picos que passariam do alto planejado são contidos (joelho suave de 3 st); o resto do contorno da persona fica como está;
- a descida ao longo da frase é desfeita em 40% (não 70%);
- a variação natural de ciclo a ciclo da voz (jitter) é mantida na reconstrução;
- em oxítona a subida começa na sílaba anterior ("jan↗-TAR↗"), que em frase longa ainda tem voz clara.
Medido no app: faixa no corpo da frase 7,8 st (padrão; original 8,8), 10,0 (Contadora; 11,3), 8,6 (Locutor; 10,9); tom médio +1,6 a +2,7 st; jitter 2,9–3,1% (original 3,4–3,6%); timbre igual. Todas as perguntas de sim/não do teste terminam acima do pico do começo (+1,0 a +10,0 st), inclusive "...chegar a tempo para o jantar?" (+3,5). Limite: quando a persona divide a pergunta na vírgula (Locutor), só o último trecho recebe a subida, e o começo pode continuar mais agudo que o fim.
Distorções nas 3 últimas palavras (verificação com 14 perguntas de finais variados, comparando com o PSOLA do Praat aplicado com a mesma curva de tom): estalos, quedas de volume de mais de 6 dB, consoantes surdas alteradas, distância de timbre quadro a quadro (MCD) e saltos de tom. A versão anterior tinha o dobro da distorção de timbre do Praat (MCD 60 × 32), 57 quedas de volume (Praat 27) e alterava 46% dos quadros de s/t/ch/f (Praat 29%). Corrigido:
- o ciclo claro reaproveitado no fim rouco vem de no máximo 50 ms antes (antes 150 ms: podia ser outro som, e o timbre mudava em "pão", "guarda");
- consoantes surdas (trecho sem periodicidade de 10 ms ou mais; da tônica em diante, só se for ruído agudo, para o fim rouco continuar subindo) ficam intactas;
- recorte de dois períodos do tom novo (com o período do original a subida grande sobrepunha 4–6 recortes e o menor desalinhamento cancelava a onda: 4× mais quedas de volume).
Resultado: MCD 44,5 (Praat 32,9), quedas 43 (27), estalos 3 (1), surdas alteradas 42% (29%), nenhum salto de tom novo. Em "A reunião foi cancelada?" e "...lugar tão bonito?" fica no nível do Praat. A subida e a personalidade não mudaram (faixa no corpo da frase 8,0 st, original 8,4).
Altura da subida "na medida" (verificação das duas últimas perguntas, que soavam mais naturais que as anteriores): a última é pergunta com "o que" (sem ajuste nenhum) e a penúltima é longa, e nela o ajuste mexe pouco (tom médio +11 Hz, pico final 173 Hz, perto do teto da Santa em afirmações, 167 Hz). As anteriores eram levadas para fora da faixa da voz: com o alvo "mediana + 8", "Vem?" ia a 251 Hz e "Chegou?" a 231 Hz (84 e 64 Hz acima do teto), com o tom médio da frase inteira até 9 semitons mais agudo, e soavam outra voz. Agora o alto da pergunta é o necessário: 3 st acima do maior pico anterior (3 st acima da mediana numa pergunta de uma palavra), sem passar de 3 st acima do ponto mais agudo da própria frase; o controle "Subida da pergunta" virou o limite (até +8 por padrão). Antes da tônica só o que passa do alto − 3 st é contido, com joelho de 1 st. Medido no app: picos finais de 163 a 194 Hz ("Vem?" 251 → 194; "Chegou?" 231 → 189; médias 181–186 → 174–182), todas as perguntas de sim/não terminando acima do começo, faixa no corpo da frase 8,1 st (padrão), 10,2 (Contadora), 9,2 (Locutor).
Em 0 o controle desliga a subida. As vozes Piper não têm as durações por som e não mudam.

### Ajustes da voz Santa nas perguntas de sim/não

Valem só na voz Santa (`VOZ_SANTA` e `perguntaDaSanta()` em `src/lab/entonacao.ts`), com a **Subida da pergunta** ligada. A voz Alex, as vozes Piper e as perguntas com "o que/quem/onde…" não mudam. As personas com voz automática chegam ao motor com a Santa (teste em `src/localPersona.test.ts`).

- **Acento na última palavra:** o gerador de fonemas deixa sem acento forte "está", "estão", "estou", "será", "é", "foi", "tem", "são" no fim da frase, e a subida caía na palavra anterior ("ISso é?", "É ISso, não é?") ou não acontecia ("Ele foi?", "Tem?", "Ele está?"). Na pergunta de sim/não a última palavra passa a ter o acento principal (`tonicaNaUltima`). Medido: o fim desses casos foi de 61–131 Hz, descendo, para 153–212 Hz, subindo.
- **Tempo da tônica:** o som sai uns 60 ms antes do que as durações do modelo dizem (45–120 ms medidos). Na proparoxítona ("MÚ-si-ca", "SÁ-ba-do") e na confirmação depois de vírgula ("…amanhã, né?") a subida começava tarde ou caía depois do fim da voz; nesses dois casos os tempos são adiantados em 60 ms, e no "né" quase sem voz a tônica passa a ser o último trecho com voz. Nas outras palavras o áudio não muda.
- **Pergunta de escolha** ("Você quer café ou chá?", `ehPerguntaAlternativa`): sobe na tônica antes do último "ou" e a última opção desce, como em São Paulo e no Rio. Antes subia no fim, como pergunta de sim/não. Depois da 1ª opção o tom volta ao do modelo em 120 ms (sem queda de uma vez) e a última opção não desce mais que 6 st abaixo da mediana (sem voz rouca). "Você vem ou não?" e "Ou você vem?" continuam de sim/não.
- **Pergunta aberta com preposição** (`ehPerguntaComPreposicao`): "Por qual meio?", "Para quem?", "Até quando?", "Com que direito?" descem no fim, como "Qual meio?". Antes o app as tratava como de sim/não e elas subiam. "Para quem chegou agora, está claro?" continua subindo.
- **Vírgula auxiliar na pergunta longa** (`virgulaAuxiliar`): com 10 palavras ou mais e sem vírgula, a frase lida ganha uma vírgula antes do adjunto de tempo do fim ("antes de/do/da", "depois de/do/da", "durante"), com pelo menos 5 palavras antes e 3 depois: "…a coreografia inteira, antes da apresentação de sábado?". Só no texto que vai para a voz; o texto na tela não muda. Fica sem vírgula: depois de "ou", "e", "que", preposição ou artigo; na pergunta de escolha; no estilo suspense (que divide a frase nas vírgulas). "Para o/a…" ficou de fora porque pode ser complemento do verbo ("entregou o recado para a professora").

Conferido com as personas Professor de dança e Locutor de rádio: as perguntas longas com vírgula saem iguais, byte a byte, às gravações de teste aprovadas, e afirmações, exclamações e perguntas com "o que/quem/onde…" saem iguais às de antes.

## Exclamação na voz Santa: fim enérgico

Na voz Santa, "!" e "." saíam iguais: na frase "Depois de identificar o acontecimento, e examinar sua interpretação, determine a conduta que melhor se adequar!", nas personas Professor de dança, Contadora de histórias e Locutor de rádio, a exclamação e a afirmação tinham a mesma duração, o mesmo tom mediano (diferença de até 4 Hz) e o mesmo volume (até 0,1 dB), e as duas terminavam descendo, com a última sílaba sussurrada. O modelo faz isso no fim de tudo o que gera: a pontuação final quase não muda o fim.

Agora, só na voz Santa, na frase que termina em "!" (sem "?") e sem estilo marcado (`exclamacaoDaSanta` em `src/lab/entonacao.ts`):
- **Fim enérgico:** a frase é gerada com a frase de contexto depois dela e cortada no silêncio do "!" (`fimEnergico` em `src/lab/motores.ts`). A exclamação deixa de ser o fim da fala, e a última sílaba forte sai com voz, aguda e forte. O estilo é o da frase sozinha. Na frase curta, o contexto vai antes e depois, e o contorno de tom continua vindo da frase gerada sozinha.
- **Frase longa com vírgula:** a última oração (4 palavras ou mais depois da última vírgula) é gerada à parte, depois de uma pausa de 200 ms (× controle de pausas). Na frase inteira, o fim enérgico não acontecia em toda frase longa.
- **Volume:** +2 dB × contraste. A exclamação curta já sai mais forte só pela geração e não recebe o ganho a mais (com ele ficava até 7 dB acima da afirmação).
- **Reticências com o "!"** ("Que pena…!", "Que pena...!", "Que pena!…") são lidas como "!": o gerador de sons transformava "…!" em vírgula, e a frase terminava como quem continua.
- **Interjeição "ô"** ("Ô José, venha cá!", "Ô de casa!") é lida "oh", com o mesmo som [o]: sozinho, o "ô" era lido como o nome do sinal ("ó circunflexo").
- **Ênfase na última palavra** ("A apresentação foi *boa*!"): o "!" ficava num pedaço sem letra, que não é lido, e a palavra destacada ia para a voz como afirmação; agora o "!" vai com ela.

O texto na tela não muda. Medido no app (25 exclamações × 3 personas, comparadas com a versão anterior):
- pico de tom na última sílaba forte (mediana das 25 frases, em semitons acima da mediana da frase): Professor +2,7 → +5,1; Locutor +0,1 → +6,6; Contadora +2,8 → +6,0 (138 → 170 Hz, 122 → 189 Hz, 145 → 189 Hz); o pico ficou mais agudo em 73 das 75 gravações;
- volume: frases longas +1,3 a +2,7 dB; curtas −0,4 a +5,5 dB (mediana +0,8 a +2,2 dB; "Que lindo!" fica 1,8 a 2,2 dB acima de "Que lindo.");
- ritmo: as exclamações ficaram 9–11% mais curtas no total (sem contar "Ô José, venha cá!", que perdeu o "ó circunflexo"), como na fala alegre, que é mais rápida;
- a frase longa de teste sai idêntica, byte a byte, à versão aprovada na comparação auditiva;
- afirmações, perguntas, "?!", trechos com estilo marcado (`[animado]` etc.), afirmações com "ô" e a voz Alex saem idênticos aos de antes.

Limite: a sílaba depois da tônica ainda pode sair sussurrada ("fes-ta", "es-for-ço"), como nas afirmações. Palavras em maiúsculas, risos e escrita de internet ("!!!", "boaaa", emojis) ficam como estavam.

## Ícone do app

A aba do navegador (app e laboratório) mostra a mesma marca do cabeçalho: as quatro barras de uma onda de voz, em branco sobre um quadrado na cor de destaque (#b5176e), com barras mais grossas para ficarem nítidas em 16 px.

- `public/favicon.svg`: navegadores atuais (nítido em qualquer tamanho).
- `public/favicon.ico` (16, 32 e 48 px): navegadores mais antigos e o pedido automático de `/favicon.ico` (antes dava 404).
- `public/apple-touch-icon.png` (180 px): atalho na tela inicial do iPhone/iPad.

## Tema noturno

O botão **Noturno** / **Claro** no topo do app e do laboratório troca o tema. A escolha fica salva no navegador e vale para as duas páginas; sem escolha, o app segue o tema do sistema (claro ou escuro). O tema é aplicado antes de a página aparecer, sem piscar o claro.

O noturno mantém a identidade do app (azul-marinho e magenta) com o papel escuro. Todas as combinações de texto passam no contraste mínimo de leitura (4,5:1 ou mais). As cores das marcações continuam as mesmas nos fundos cheios e ficam mais claras quando viram texto no editor. As cores ficam em variáveis no começo de `src/styles.css` e `src/lab/lab.css` (bloco `:root[data-tema="noturno"]`).

## Laboratório de voz

A página **/laboratorio** (link no topo do app) compara duas versões da mesma fala, A e B, com vozes masculinas que rodam **no navegador**, sem API paga:

| Voz | Motor | Origem do download | Tamanho |
|---|---|---|---|
| Cadu (padrão) | Piper | Hugging Face (rhasspy), locutor brasileiro | 63 MB |
| Faber | Piper | Hugging Face (rhasspy), locutor brasileiro | 63 MB |
| Jeff | Piper | Hugging Face (rhasspy), locutor brasileiro | 63 MB |
| Edresson | Piper | Hugging Face (rhasspy), qualidade baixa | 63 MB |
| Alex, Santa | Kokoro | jsDelivr | 92 MB (modelo compartilhado) |
| Davi, Igor, Kauã, Vitor, Otávio, Marcelo | Phonon (Gradium) | arquivos escolhidos por você (modelo fechado no Hugging Face); vozes do catálogo da Gradium | 75 MB (modelo compartilhado) |

Cada voz é baixada uma vez e fica guardada no navegador. Controles:

- **Todas as vozes:** velocidade, pausas entre frases, vogais átonas, sotaque, timbre, ênfase das palavras marcadas, contraste de volume entre emoções e andamento da `[contagem]` (BPM, com cada número caindo no tempo).
  - **Vogais átonas:** som fechado (á é ó) ↔ aberto (â ê ô), nos termos do projeto. O lado â ê ô é o do falar paulista e carioca. Só as vogais átonas mudam.
  - **Sotaque:** neutro, paulistano (r batido) ou carioca (s chiado, r aspirado).
  - **Timbre:** brilhante ↔ encorpado (equalização; encorpado soa mais grave e maduro).
  - **Ênfase:** palavras entre `*asteriscos*` saem mais lentas, mais fortes e com uma pausa antes.
- **Estilo `[suspense]`:** devagar, mais baixo e grave, com a frase dividida nas vírgulas, cada parte mais lenta e uma pausa antes do desfecho. Predefinições **Suspense** e **Maturidade**.
- **Kokoro:** tom (mais leve ↔ mais grave) e expressividade, que mistura a entonação de uma voz doadora sem mudar o timbre.
- **Piper:** variação de entonação (`noise_scale`) e variação de ritmo (`noise_w`).

Cada tomada mostra duração, tom médio, variação do tom (semitons), pausas e faixa de volume, e a tabela de comparação mostra a diferença entre A e B. Dá para baixar o WAV e copiar os ajustes em JSON.

### Voz Phonon (Gradium)

O Phonon 40m em português (lançado em outubro de 2026) foi treinado em português do Brasil e lê o texto direto, sem os fonemas do espeak. No teste cego da própria Gradium em português do Brasil, teve Elo 2144 contra 1633 da Kokoro. Ele roda no navegador pelo pacote `phonon-tts` (WebAssembly com várias threads, num worker próprio).

- **Arquivos do modelo:** o modelo é fechado no Hugging Face (é preciso aceitar os termos) e o pacote não tem como mandar uma chave. O painel **Arquivos do Phonon** do laboratório, que aparece quando uma tomada usa uma voz Phonon, baixa tudo uma vez:
  1. Entre na sua conta do Hugging Face, abra huggingface.co/gradium/phonon-40m-pt e aceite os termos (aprovação automática).
  2. Em huggingface.co/settings/tokens, crie um token do tipo **Read**.
  3. Cole o token no painel e clique em **Baixar do Hugging Face**: o laboratório lista os arquivos pela API, baixa `config.json`, `tokenizer.json`, `model.q8.gguf` e a voz padrão do modelo (cerca de 77 MB com as seis vozes) e guarda tudo no navegador.

  O token só vai nos pedidos ao huggingface.co; o navegador o tira ao seguir o redirecionamento para o servidor de arquivos. Ele não fica guardado. Sem token, os erros dizem o que fazer: 401 (token não aceito) ou 403 (termos ainda não aceitos com essa conta). Quem já baixou os arquivos pode escolhê-los do computador no mesmo painel. Eles ficam guardados só no seu navegador (mesmo cache que o pacote lê), sem ir para o site nem para o GitHub. **Apagar arquivos do Phonon** tira os arquivos de lá.
- **Vozes:** as seis vozes masculinas do Brasil do catálogo `gradium/phonon-voices` (Davi, Igor, Kauã, Vitor, Otávio, Marcelo) vêm junto no download com o token, ou no primeiro uso de cada uma. Se o download falhar, escolha também os arquivos `.safetensors` delas no mesmo painel (o nome do arquivo é o identificador da voz, por exemplo `NuUr_x5V90hSHzCJ.safetensors` para Davi).
- **Controles:** velocidade, pausas, vogal final, timbre, ênfase, contraste e andamento valem como nas outras vozes; **Variação da fala** é a temperatura do modelo (0,30 padrão; o mesmo texto com o mesmo valor sai sempre igual). Os ajustes de fonemas (vogais átonas, pronúncia brasileira, sotaque) e os da Kokoro (tom, expressividade, subida da pergunta, sopro do t, nitidez do s) não valem para ele. As pronúncias personalizadas da pessoa valem, trocando a palavra no texto.
- **Velocidade:** a duração é mudada depois de gerar, sem mudar o tom (WSOLA, `esticar` em `src/lab/audio.ts`). O modelo em português tem um controle de ritmo próprio (`duration_delta`), mas ele só é fixado ao carregar o modelo e, medido em 9 frases, mudou a duração de forma irregular: com +0,3, de 6% a 23% mais longa conforme a frase; com −0,2, uma frase ficou mais longa em vez de mais curta.
- **Estalos nas pontas:** toda fala que sai do Phonon começa com um estalo de 10 ms (~−40 dB do pico) seguido de ~140 ms de silêncio, e às vezes termina com outro. O corte de silêncio do laboratório os tomava por som. Agora os trechos com som de menos de 30 ms antes da primeira e depois da última sílaba viram silêncio (`limparPontas` em `src/lab/phonon.ts`): a fala passa a começar aos 20 ms em vez de 160 ms.
- **Comparação com a Santa** (11 frases gravadas no laboratório, todas na predefinição "Referência aprovada"; a voz padrão do modelo, `default-voice.safetensors`, é a do Marcelo, arquivo idêntico):

  | Voz | Nitidez (HNR) | Shimmer | Tom mediano | Faixa de tom | Maior salto por frase |
  |---|---|---|---|---|---|
  | Santa (Kokoro) | 7,5 dB | 12,5% | 133 Hz | 11,3 st | 8,7 st |
  | Davi | 15,3 dB | 7,7% | 155 Hz | 11,5 st | 6,4 st |
  | Igor | 16,3 dB | 7,6% | 156 Hz | 8,2 st | 6,1 st |
  | Kauã | 11,6 dB | 9,2% | 168 Hz | 12,7 st | 11,0 st |
  | Vitor | 16,3 dB | 6,8% | 181 Hz | 11,5 st | 10,9 st |
  | Otávio | 13,7 dB | 9,2% | 114 Hz | 11,3 st | 8,9 st |
  | Marcelo | 15,0 dB | 8,4% | 149 Hz | 12,1 st | 8,6 st |

  Todas as vozes do Phonon são menos ásperas que a Santa (HNR maior). Otávio é a mais grave; Igor, a de melodia mais estável. As afirmações terminam descendo sem ajuste. Nas perguntas o Phonon não tem a subida da Kokoro: "Ele chegou?" sobe em todas (+2 a +6 semitons), mas "Você está sozinho?" não sobe em nenhuma (de 0 a −9 semitons). Na lista, faz pausas de ~360 ms nas vírgulas.
- **Licença:** o modelo é CC BY-NC 4.0, **sem uso comercial**. O pacote `phonon-tts` é MIT ou Apache-2.0.
- **Pacote sem empacotar:** o build copia o pacote inteiro para `dist/vendor/phonon-tts-<versão>/` (16 MB, quatro versões do WebAssembly) e o laboratório o carrega de lá. O Vite 8 referencia o worker do pacote, mas não o grava em `dist/` quando ele é aberto de dentro do worker do laboratório. `public/_headers` dá a essa pasta o isolamento que as threads pedem.

O modelo roda num Web Worker com `onnxruntime-web`. Para usar várias threads, a página precisa de isolamento entre origens: o arquivo `public/_headers` já configura isso na Cloudflare. A pronúncia usa o espeak-ng (pacote `ephone`), que é **GPL-3.0**: ao publicar o app com o laboratório, o código precisa seguir uma licença compatível.

## Rodar no seu computador (opcional)

Só é preciso para desenvolver. Requisitos: Node.js 22.

```bash
npm install
cp .dev.vars.example .dev.vars   # preencha as chaves dos motores que for usar
npm run dev                      # abre em http://localhost:5173
```

## Perfil da voz

| Opção | Valores | Como é usado |
|---|---|---|
| Sexo da voz | Feminina, Masculina, Neutra | Escolhe a voz automaticamente e entra na instrução |
| Idade | Criança, Jovem, Adulta, Madura, Idosa | Escolhe a voz automaticamente e entra na instrução |
| Entonação | Conversa, Narração, Didática, Locução, Acolhedora, Dramática, Jornalística, Lúdica | Instrução (OpenAI/Gemini) ou tags de áudio (ElevenLabs) |
| Ritmo | 1 (bem lento) a 5 (rápido) | Instrução e velocidade |
| Intensidade | Contida, Moderada, Vibrante | Instrução e tom |

Com **Escolher a voz automaticamente** ligado, o app troca a voz sempre que você muda sexo ou idade, usando o perfil de cada voz (fixo para OpenAI e Gemini, vindo da sua conta na ElevenLabs, deduzido pelo nome no navegador). Os motores raramente têm vozes infantis de verdade: em "Criança", a idade vai como instrução e a voz escolhida é a mais próxima.

## Sugestão por análise do texto

O botão **Sugerir voz e marcações** lê o texto e propõe:

- o tipo de texto (aula, história infantil, notícia, anúncio, meditação, poema, narrativa…);
- sexo e idade de quem narra, **só quando o próprio texto dá pistas** (ex.: "estou cansada", "meus netos"); sem pista, mantém o que está;
- entonação, ritmo e intensidade, com os motivos de cada escolha;
- as marcações de emoção frase a frase.

Você marca o que quer aplicar, pode criar uma nova persona com a sugestão e pode desfazer as marcações aplicadas.

- **Com IA** (OpenAI `gpt-5.4-mini` ou Gemini `gemini-3.8-flash`, configuráveis em `wrangler.jsonc`): entende contexto e ironia. O Worker confere que a IA não mudou nenhuma palavra; se mudou, as marcações são descartadas. Textos acima de 8.000 caracteres: a IA analisa o início e as marcações vêm da análise rápida.
- **Análise rápida** (sem IA, no navegador): regras de vocabulário e pontuação. Funciona offline e é a reserva se a IA falhar.

## Marcações no texto

Escreva tags entre colchetes ou use os botões acima do editor. Com um trecho selecionado, o botão de estilo envolve o trecho e fecha com `[normal]`.

**Estilos** valem até a próxima marcação ou até `[normal]`:
`[animado]` `[calmo]` `[sério]` `[triste]` `[sussurrando]` `[gritando]` `[curioso]` `[misterioso]` `[sarcástico]` `[contagem]`

**Efeitos pontuais:**
`[risada]` `[suspiro]` `[pausa]` `[pausa longa]` `[tosse]` `[surpresa]`

**Lista:** `[lista] … [/lista]` lê o trecho como lista: um item por linha, ou separados por ";" ou ponto; marcadores ("- ", "•", "1.", "a)") são ignorados. Na voz local os itens saem com a mesma altura e o mesmo volume (ver "Lista lida em partes"); nos outros motores as marcas somem.

**Estilo livre:** qualquer outra palavra entre colchetes vira instrução, por exemplo `[voz de locutor de rádio]`. Na ElevenLabs ela é repassada como está, então tags em inglês da própria ElevenLabs (`[British accent]`, `[mischievously]`) também funcionam.

Acentos e maiúsculas não importam: `[SÉRIO]` e `[serio]` são a mesma tag.

## Como cada motor usa a persona

| | Personalidade | Marcações de estilo | Efeitos pontuais |
|---|---|---|---|
| **OpenAI** | Vai como instrução em linguagem natural | Cada trecho é gerado com a própria instrução, e os áudios são unidos | Só pausas (risada etc. são ignoradas) |
| **ElevenLabs** | Vem da voz escolhida + tags de base | Viram tags de áudio em inglês dentro do texto | Todos |
| **Gemini** | Vai como estilo de cada trecho | Cada trecho recebe seu próprio estilo, num pedido só | Todos |
| **Voz local** | Idade, ritmo, energia e entonação viram tom, velocidade, pausas e expressividade | Ajustam velocidade, volume, tom e pausas de cada frase | Pausas |
| **Navegador** | Só ritmo e energia (velocidade e tom) | Ajustam velocidade, tom e volume | Só pausas |

## Detalhes técnicos

- Todos os motores devolvem PCM 16-bit, 24 kHz, mono. O Worker junta os pedaços e entrega um WAV.
- Textos longos são divididos em fins de frase, respeitando o limite de cada motor. Os blocos são gerados em paralelo e remontados na ordem.
- **Cache:** o mesmo texto com a mesma persona e o mesmo modelo é guardado por 7 dias e não é cobrado de novo. O cache do Worker só funciona em domínio próprio; em `*.workers.dev` ele é ignorado.
- Personas e o último texto ficam salvos no navegador (localStorage).

## Comandos

| Comando | O que faz |
|---|---|
| `npm run dev` | Site + API em modo desenvolvimento |
| `npm test` | Testes das marcações, da análise e das chamadas aos motores (com respostas simuladas) |
| `npm run typecheck` | Verifica os tipos do frontend e do Worker |
| `npm run build` | Verifica tipos, roda os testes e gera o site (é o que a Cloudflare executa) |

## Estrutura

```
shared/      código usado pelo site e pelo Worker
  markup.ts    parser das marcações e conversão para cada motor
  perfil.ts    sexo, idade, entonação, ritmo e intensidade: o que cada opção significa
  persona.ts   persona → instrução de voz, personas padrão, migração de versões antigas
  voices.ts    vozes com perfil (sexo/idade) e escolha automática
  analise.ts   análise rápida, prompt da IA e validação da resposta
worker/      backend (Cloudflare Worker)
  index.ts     rotas /api/engines, /api/voices, /api/speak, /api/analyze, cache e código de acesso
  engines/     uma integração por motor + análise por IA
  audio.ts     PCM → WAV, junção e paralelismo
src/         frontend (TypeScript puro)
  main.ts      tela, personas e geração
  local.ts     voz local: motor em Web Worker, reprodução enquanto gera, WAV final
  localPersona.ts persona → ajustes da voz local
  editor.ts    editor com marcações coloridas e faixa de interpretação
  sugestao.ts  janela de sugestão da análise
  lab/         laboratório de voz: motores Kokoro, Piper e Phonon, prosódia, medições, interface A/B
  browserTts.ts voz do navegador
```
