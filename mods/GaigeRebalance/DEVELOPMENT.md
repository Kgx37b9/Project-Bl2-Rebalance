# Development Notes - GaigeRebalance

Versão pública **1.0**. As seções históricas registram versões de desenvolvimento. Consulte [README.md](README.md) para o comportamento atual.

## Auditoria de lançamento em 8 de dezembro de 2026

Foram revisados os pontos de entrada de projéteis, dano, status, HUD, manutenção e limpeza. O hook de projétil reaproveita as leituras de endereço e de origem quando Mind Shock e Outburst estão ativos. Mind Shock registra o dano-base de projéteis da Gaige, admite filhos de projéteis registrados e mantém o primeiro registro ao reinicializar o mesmo projétil. O limite de 512 entradas e as referências fracas continuam limitando o estado acumulado. Aplicações idênticas de Mind Shock no mesmo lote são agrupadas antes das consultas repetidas de vida e componente de status. A manutenção de habilidades preserva o estado durante a pausa.

A revisão estática conferiu os 43 handlers registrados e verificou a ausência de varreduras globais de atores e chamadas externas de arquivo, rede ou processo no módulo. Os 519 testes da Gaige passaram. Eles incluem os novos casos de pausa, autoria e preservação dos projéteis, e aplicação duplicada de choque. O pacote foi conferido por conteúdo, integridade ZIP, sintaxe Python e metadados.

A captura nativa da versão de desenvolvimento 1.0.31 confirmou aplicações de Mind Shock e o HUD de Make It Sparkle contra Terramorphous. O maior intervalo registrado na rodada de 13.396 ticks foi de 51,36 ms. Evil Enchantress estava sem pontos nessa rodada. As últimas mudanças da auditoria passaram pelos testes offline. Ainda falta retestar no BL2 a troca de arma com projétil em voo, a retomada após pausa e o modo cooperativo.

## Potent as a Pony - transferencia confirmada no motor (2026-11-16)

Log0.1.28, amostras16:17Z: cinco registros, dois com transferencia e tres semDeathtrap. Em5/5, primeiro danoaposdefesas2228.986328125 -> parcelaGaige1671.73974609375 (75%) e transferencia557.24658203125 (25%). Perda realGaigeHP1166.173706->361.133057 eescudo1155.598755->288.899658 soma1671.739746; DT30123.066406->29565.820313 perde557.246094 (~25%, errofloat<.001). Segunda amostra803.669739 ->Gaige602.752304/DT200.917435; perdaDTmedida200.917969, tambem25%. GaigeHP159.872818->0 nessa amostra, entao perda realGaige214.041504 nao chega a602.752304: limitacao pela vida disponivel ao entrarFFYL, nao uma segunda transferencia incorreta.

Tres registrossemDT: resultnot_redirected/deathtrap_presentFalse, sem tentativa de transferir. Busca deERROR/Traceback/erroPony no log nao encontrou ocorrencias. Confirmado emgame o split75/25 e comportamento semDT nessa sessao; nao extrapolar para outrosranks, coop, morteDT ou bonusMaximumHealth, que nao foram medidos por essa captura. Nenhuma alteracao de gameplay ou versao nesta verificacao; diagnostico permanece habilitado.

## The Better Half - preview isolado (2026-11-15)

Preview e efeito real compartilhavam WeaponFireInterval, permitindo que a apresentacao agregasse linhas do mesmo atributo e dependesse do sinal do intervalo. Separado atributo privado GR_MaximumFireRate clonado do atributo nativo, usado apenas por TARGET_None e pela apresentacao. Preview positivo .10/rank e SIGNSTYLE_Positive; efeito real preservado em WeaponFireInterval negativo com inicializador baseado no magazine. Signature inclui identidade do atributo, evitando deixar linha antiga apos reconfiguracao. 18 testes focados/adjacentes aprovados: curva real, maximo positivo em ranks1/5/11, COM, estabilidade e dependencia ausente; sintaxe valida. Confirmar na UI +10% em1/5 e +50% em5/5; sem pacote/instalacao.

## Revisao de tipagem e referencias opcionais (2026-11-15)

Sete avisos Pylance corrigidos com guardas explicitas: initializer individual antes de ValueFormula; reservation de Sterner tipado dict[str, Any] para aceitar WeakPointer no lugar do callback vazio; refs locais validadas de More Pep/Burn e controlador nao nulo antes do hook; chave de atributo validada antes de consultar SMALLER_ATTRIBUTES; Electric Cherry usa o world ja validado pelo contexto. Sem alterar formulas, condicoes de ativacao, duracoes, efeitos ou criar consultas adicionais ao motor. 66 testes das habilidades afetadas/fundacao e2 verificacoes focadas de Smaller aprovados; AST valido. CLI Pyright indisponivel neste ambiente; confirmar ausencia dos avisos no Pylance do editor. Validacao de gameplay anterior nao e substituida pelos mocks.

## Myelin 0.1.2 (2026-11-15)

Caminho nativo GD_Tulip_Mechromancer_Skills.LittleBigTrouble.Myelin confirmado no dump. Original: ShockImpact/StatusEffectDamageModifier MT_Scale -.06 por rank e ShieldMaxValue .03. Novos valores: -.05 nos seis atributos de impacto/status de Shock, Corrosive e Incendiary; .06 em ShieldMaxValue. Preservados alvo, tipo de modificador, constraints, icone e apresentacoes nativas. AttributePresentationDefinition_45 passa a Elemental Resistance mantendo OppositeSign para apresentar resistencia positiva. Sem preview manual ou rank congelado.

Rows e formulas sao copiadas antes da escrita de arrays nativos. Comparacao tolera representacao float32 e evita reescrever dados estaveis. Falta de qualquer dependencia deixa a skill intacta e pendente; a manutencao existente tenta novamente no contexto local valido, sem novo timer ou busca global. Grade efetivo inclui COM uma vez; sete efeitos entram na manutencao ja existente.

20 testes aprovados:6 Myelin e14 fundacao/COM adjacentes, cobrindo coeficientes/ranks1,5,11, apresentacao, idempotencia float32, asset ausente, retry e troca/remocao de COM. Sintaxe/TOML conferidos. Validacao no jogo/coop pendente; sem pacote ou instalacao. Testar30% escudo e25% resistencia em5/5 e retirar mod de classe para verificar atualizacao dos valores.


## Base atual 0.1.1 (2026-11-15)

Registro explicito register_tuned_skill limitado a Gaige. Nenhuma skill foi registrada ou rebalanceada; o hook retorna antes de consultar o jogo enquanto o registro estiver vazio.

Para futuras skills, Skill.Grade efetivo inclui COM uma unica vez, sem somar equipamento ou instancias duplicadas. Assinaturas de equipamento, definicao, rank e estado evitam reenviar efeitos estaveis. Manutencao limitada a uma vez por segundo, no controlador local com autoridade, sem buscas globais nem hooks por projetil/dano.

Troca de mundo/pawn, viagem, destruicao, arvore e disable invalidam caches. WeakPointers e nova validacao apos callbacks protegem a reconstrucao; o snapshot e abandonado depois dessas chamadas. Erros recebem intervalo de tentativa e log unico por tipo. Futuras alteracoes na propria definicao devem invalidar assinaturas mesmo se a skill ja estiver registrada.

Caminhos conferidos nos dados nativos: GD_Tulip_Mechromancer.Character.CharClass_Mechromancer e GD_Tulip_Mechromancer_Skills.*. Sem imports de outros rebalances, helpers de Deathtrap ou HUD nesta etapa.

14 testes isolados aprovados: registro vazio, ranks/equipamento, troca e remocao de COM, respec, efeitos estaveis, reconstrucao e invalidacao durante callbacks, controlador remoto, pausa, viagem/disable, definicoes duplicadas, manager ocupado e erros limitados. Sintaxe/TOML e links conferidos. Mocks nao comprovam execucao no motor; gameplay e coop pendentes. Sem pacote gerado ou instalado.

## Base inicial 0.1.0 (2026-11-15)

Projeto independente criado no mesmo padrão documental dos demais personagens. O Python apenas chama build_mod com listas vazias de hooks, comandos, atalhos e opções. Não importa módulos dos outros personagens ou do Endgame, não carrega pacotes e não modifica dados do jogo.

## Diretrizes para as próximas implementações

- Confirmar caminhos, atributos, fórmulas e grafos nativos antes de alterar skills ou Deathtrap.
- Usar o Grade efetivo nativo para mods de classe, sem somar pontos de equipamento novamente.
- Separar dano da personagem, dano de Deathtrap e demais fontes conforme a regra de cada habilidade.
- Reutilizar a manutenção necessária; evitar buscas globais e leituras de skills por projétil ou instância de dano.
- Guardar atores por referências fracas e invalidar contextos na viagem, morte e desativação. Abandonar snapshots após callbacks que alterem skills ou recursos.
- Para HUD, usar ícones nativos e verificar espaços ocupados antes de registrar um indicador.
- Manter textos de jogo e documentação pública em inglês. Registrar somente referências efetivamente utilizadas, sem afirmar compatibilidade ou testes não realizados.
- Testar apenas o trecho alterado e integrações adjacentes.

O conhecimento acumulado permanece no arquivo central `Conhecimento/GUIA_CONHECIMENTO_MODS.md` do workspace; este documento registra apenas o desenvolvimento específico do módulo.

## Validação inicial

Verificações aprovadas: seis arquivos esperados, sintaxe Python, TOML, concordância de versão0.1.0, links locais do README e licença igual à adotada nos outros personagens. Importação isolada com mock de mods_base confirmou um único registro, com listas vazias de hooks, comandos, atalhos e opções. Não substituem a validação dentro do jogo. Não houve instalação nem geração de `.sdkmod`.

## Wires Don't Talk 0.1.3 (2026-11-15)

Definicao nativa LittleBigTrouble.WiresDontTalk: InstigatedShockDamageModifier e InstigatedShockStatusDamageModifier originalmente .03/rank MT_Scale. Ambos passam a .06 em BaseModifierValue e PerGradeUpgrade; descricao, apresentacao, alvo e demais propriedades preservados. Registro na manutencao de COM existente; retry pendente sem novo hook/timer. Ao registrar nova definicao durante manutencao, abandonar contexto invalidado pelo registro antes de reenviar efeitos. Cinco testes focados/adjacentes aprovados: coeficientes/COM, estabilidade float32, assets ausentes/layout inesperado, Myelin/COM e retorno vazio. Sintaxe/TOML conferidos; jogo pendente. Sem pacote ou instalacao.

## Cooking Up Trouble 0.1.4 (2026-11-15)

Removida linha de HealthPassiveRegenerationRate, deixando apenas TARGET_None com .08/rank para apresentacao. Removido AttributeExpressionEvaluator_20 (magazine cheio), preservado OnFootOrRidingInBack; tipo HUD passa a untracked porque nao ha buff persistente. Descricao e stat Health Restored substituem texto por segundo. Arrays/formulas/constraints copiados antes de atribuicao.

ReloadDone PRE confirma bAmmoRefilledDuringReload e ReloadCnt maior que AmmoLeftInClipDuringReload; POST_UNCONDITIONAL revalida dono/arma/pawn/mundo/autoridade/vida e usa GetSkillGrade atual uma vez. Cura min(maxHealth,health+maxHealth*.08*rank), sem scans de ActiveSkills, timer ou ICD novo. Frames pareados com WeakPointer impedem duplicacao em callbacks aninhados; reset invalida frames pendentes, sem acessar atores apos SetHealth. 7 testes novos e14 de fundacao/COM passaram, incluindo cancelamento, sem reserva, COM, limite de vida, morte, viagem, callbacks aninhados e idempotencia. Sintaxe/TOML conferidos. Jogo/coop pendentes, sem pacote ou instalacao.

## Fancy Mathematics 0.1.5 (2026-11-15)

Duas formulas nativas Misc.Init_FancyMathematics_ShieldDelayFormula e ShieldRechargeRateFormula usam Level=(1-HealthCurrentPercentOfMaxValue). Trocado apenas BaseValueAttribute para D_Attributes.ShieldResourcePool.ShieldCurrentPercentOfMaxValue, confirmado no dump. Preservados Level1/-1, Multiplier/Power/Offset, efeitos, coeficientes, apresentacoes e Grade. Quanto menor escudo, maior bonus. Copias de ValueFormula/Level e validacao de ambas antes de gravar evitam alterar formula parcial. Descricao principal atualizada, sem novo timer/hook.5 testes focados/adjacentes aprovados; sintaxe/TOML validos, motor pendente. Sem pacote ou instalacao.

## The Better Half 0.1.6 (2026-11-15)

Definicao BestFriendsForever.TheBetterHalf e atributo Misc.Att_TheBetterHalf_ClipPercentFull confirmados no dump; ratio nativo e WeaponBulletsRemainingInClip/WeaponClipSize. Novo fator privado GR_MagazineFireRate usa BalanceFormula (-2*ratio+2), limites0..1 e BASEVALUE_InitializationDefScalesBaseValue, multiplicando coeficiente MT_Scale de WeaponFireInterval -.10/rank. Assim100% pente=>0,75%=>metade,50% ou menos=>maximo. Inicializador clonado de template nativo com structs copiados; nao altera Fancy Mathematics.

Removido somente constraint AttributeExpressionEvaluator_20 (threshold <=.5), preservado on-foot. TARGET_None separado mostra maximo por rank, sem initializer dinamico; EAttributeValueSignStyle.SIGNSTYLE_OppositeSign confirmado nos headers evita rodape negativo. Sem novos hooks/timers/scans por disparo.6 testes focados/adjacentes aprovados: curva/ranks1,5,11, cap, preview, constraints, COM10->5, idempotencia, dependencia ausente, fundacao e Fancy adjacente. Sintaxe/TOML validos; motor pendente. Sem pacote/instalacao.

## Made of Sterner Stuff 0.1.7 (2026-11-15)

Removidos todos os efeitos antigos (jogadora/pet/melee). Main fica somente com TARGET_None -.03/rank para preview; stat usa OppositeSign e mostra limite5/duracao7s. Helper privado GR_Resistance clonado do main usa9 tipos nativos de resistencia, alvo somente Self, MT_Scale -.03 e Grade=rank*stacks, bSubjectToGradeRules=False e EEffectDurationType.DURATION_Timed7s. Resistencia segue formula nativa, sem criar multiplicador separado. Nao foi solicitado indicador novo no HUD.

TakeDamage PRE/POST confirma perda real de vida ou escudo antes de conceder um stack. Nao ha ICD novo. Stacks0..5 compartilham expiracao7s renovada por hits; no cap so StartTime muda, sem reativar helper ou reescrever efeitos. Rank vem de WeakPointer da skill real capturada no snapshot compartilhado (nao GetSkillManager/ActiveSkills por hit e nao pontos COM somados manualmente). Primeira ativacao readquire contexto e snapshot apos callbacks; reserva pendente impede duplicar helper se publicacao nativa atrasar. UpdateGrade encerra passagem, sem usar snapshot anterior.

Manutencao existente usa mesmo snapshot para corrigir COM, respec, expiracao/morte e helpers orfaos. Viagem/desativacao remove helper antes de invalidar caches; Destroyed apenas esquece atores. Reset anula frames pendentes e referencias, nao usa bDeleteMe em Skill UObject. 11 testes novos e14 fundacao/COM passaram: coeficientes,9 tipos,self-only,5 stacks,75% em5/5, cap sem writes repetidos, refresh/expiracao, escudo/vida, dano ignorado, nao alocada/FFYL/remoto, COM/respec, viagem/disable, callbacks aninhados/invalidados, publicacao atrasada. Sintaxe/TOML conferidos; gameplay/coop pendentes. Sem pacote ou instalacao.

## Upshot Robot / Sharing is Caring 0.1.8 (2026-11-15)

Dump confirma Branch_BestFriendsForever.Tiers[2].Skills[1]=UpshotRobot e Tiers[5].Skills[0]=SharingIsCaring; ambas celulas centrais ja ocupadas, sem alterar Layout_BestFriendsForever. Troca feita antes de PlayerSkillTree.Initialize, com copia de TODAS as linhas Tiers antes de reatribuir array, readback das duas celulas e idempotencia. Preservados outros skills e PointsToUnlockNextTier. Reiniciar para criar arvore viva com ordem nova.

UpshotRobot_DamageStack recebe linha adicional WeaponDamage MT_Scale TARGET_Self, Base=.10 e PerGrade=0 por instancia nativa de acumulo, sem inventar novo contador ou somar rank ao stack. Preservados efeitos originais de melee Self/Pets e incremento Att_UpshotRobot_MeleeDamageStacks, constraints de Deathtrap, grafo, Slot9 e KillEvents. Gaige recebe gun damage; Deathtrap nao recebe esse novo bonus. Main ganha somente preview TARGET_None e apresentacao privada Gun Damage per Stack. Sharing is Caring permanece com mesmo efeito/MaxGrade1; descricoes de duration/melee mantidas.

7 testes focados/adjacentes aprovados: posicoes, demais celulas e requisitos, idempotencia/nao duplicacao, novo efeito Self-only .10, preview/descricao, grafo/contador intactos, asset/celula desconhecida sem alteracao parcial e simulacao de views de tiers invalidadas ao gravar array. Sintaxe/TOML validos. Sem novo hook/timer, pacote ou instalacao; jogo/coop pendentes.

## More Pep 0.1.9 (2026-11-15)

Preservados os4 efeitos nativos de chance de MorePep. Nova linha TARGET_None .40/rank e apresentacao privada Electrocute Duration fornecem preview nativo com COM; descricao superior apenas acrescenta efeito novo. Atributos nomeados ShockDurationResistanceModifier nao foram usados como substituto de duracao aplicada: foi seguido o escopo de BaseDuration validado em Scorn, consultando somente o fonte proprio de Maya como referencia, sem importa-lo/edita-lo.

ApplyStatusEffect PRE/POST_UNCONDITIONAL multiplica temporariamente BaseDuration.BaseValueScaleConstant por1+.4*Grade, apenas STATUS_EFFECT_Shock finito, autor Gaige local com autoridade e alvo inimigo. Fonte/rank vem de WeakPointer capturado no snapshot compartilhado; identidade de definicao e enum/opinion em cache. Sem scans de ActiveSkills/ActiveStatusEffects por aplicacao. Spreading e DamageCauser resolvem autoria quando InstigatedBy ausente. Escopos nested suspendem/restauram pai para outra autoria nao herdar duracao nem multiplicar duas vezes. Post incondicional e reset restauram formula; mudancas externas sao preservadas e falha parcial reverte antes da aplicacao nativa. Nenhuma definicao de status permanece alterada apos a chamada.

11 testes novos +14 fundacao/COM aprovados: preservar chances/preview, ranks1/5/11, shock-only, infinito, nao alocada, alvos proprios/amigos/remotos, nested proprio/alheio, spreading/causer, reset, mudanca externa, idempotencia e rollback parcial. Sintaxe/TOML conferidos. Confirmacao no jogo/co-op pendente; sem pacote/instalacao. Testar efeito de choque com MorePep5/5: duracao3x; fogo/corrosao/slag inalterados.

## Strength of Five Gorillas 0.1.10 (2026-11-15)

Usuario confirmou SOMENTE Gaige, sem Deathtrap. Removidas linhas antigas InstigatedMeleeDamageModifier Self/Pets; main fica com TARGET_None .04/rank para preview e texto Damage. Novo efeito usa a mesma abordagem propria de Crisis Management/Pressure: multiplicar coeficiente Received*DamageModifier atual do controlador do alvo, temporariamente, durante AdjustDamage; modificador MT_PostAdd com Value=coeficiente_atual*.04*Grade. Resultado antes*(1+.04*Grade), multiplicativo com bonus comuns de arma e demais coeficientes, sem duplicar dano, criticos ou procs.

Seis fontes Bullet/Grenade/Melee/Rocket/StatusEffect/Skill; subclasses resolvidas por ancestral ate16 niveis, cache de nomes limitado64, fallback seis campos para fonte desconhecida. Modificadores privados reutilizados por profundidade/campo, ate8 profundidades (48 objetos). Autor deve ser controlador local de Gaige: pet/aliados/NPC excluidos antes de consultas de contexto. Grade vem da skill real por WeakPointer capturada no snapshot compartilhado; nao ha scan de skills por hit.

Scope salva WeakPointer de alvo/world e somente seus modificadores. Nested mesmo alvo suspende pai, inclusive autoria alheia, e POST_UNCONDITIONAL restaura filho/pai sem aplicar fator duas vezes. Coeficientes <=0 preservados; curas, danozero, remoto/pausa/estado invalido excluidos. Readback confirma fator; rollback remove modificador apos falha parcial. Reset desenrola e cancela frames; referencias sao revalidadas apos callbacks nativos de atributos, preservando alteracoes externas.

11 testes novos +14 fundacao/COM passaram: preview/remocao antiga,6 fontes/ranks1,5,11, exclusaoDeathtrap, nestingproprio/alheio, subclasses/fallback, imunidade/curas, falha parcial, reset durante callback, preservacao externa, reuso sem alocacao porhit e contextos invalidos. Sintaxe/TOML validos; motor e coop pendentes. Sem pacote/instalacao; outros rebalances nao foram alterados.

## 20% Cooler 0.1.11 (2026-11-15)

BestFriendsForever.20PercentCooler usa ActiveSkillCooldownConsumptionRate MT_Scale .06/rank. BaseModifierValue/PerGradeUpgrade passam a .10, mantendo demais propriedades, descricao, preview e GradeCOM.4 testes focados/adjacentes aprovados: ranks1/5/11, COM10->5, estabilidade float32, dependencia/layout invalidos e idle. Sintaxe/TOML validos; jogo pendente. Taxa de cooldown +50% em5/5, nao reducao direta de50% no tempo. Sem pacote/instalacao.

## Electric Cherry 0.1.12 (2026-11-15)

Identificador salvo ShockAndAAAGGGHHH mantido; apenas SkillName vira Electric Cherry. Grafo nativo OnWeaponReloaded/CauseDamage_4 preservado, sem novas explosoes, raio/FX/audio/chance de status alterados. Main antigo tinha somente linha TARGET_None para flavor text; substituida por WeaponReloadSpeed MT_Scale -.20, PerGrade0 (bonus passivo fixo20%, nao por rank). Stat nativo agora usa atributo de reload e OppositeSign, com x3 da nova no bloco inferior; descricao principal sem percentuais.

CauseDamage PRE/POST_UNCONDITIONAL por endereco exato usa AmmoLeftInClipDuringReload==0, nao o magazine ja reposto. Apenas chamada de Gaige local/autoridade, contexto ou SelfObject de skill dono e instigador validados. Triplica BaseValueScaleConstant de DamageFormula e StatusEffectDamage preservando initializer original Init_PlayerSkillDamage e escalamento global. Parciais/autor estrangeiro ficam normais. Nested suspende pai para nao herdar ou aplicarx9; reset restaura escopos em ordem reversa. Cleanup desfaz somente a escala propria e preserva mudancas externas em constantes/initializers. Nenhuma formula fica permanentemente alterada.

12 testes novos +14 fundacao/COM aprovados: nome/passiva/identificadores, nova/base/DoT, vazio/parcial, nested proprio/alheio, reset, mudancas externas de escala/constante, contexto remoto/sem pontos, escala nao finita, idempotencia e dependencias. Sintaxe/TOML validos. Sem pacote/instalacao; confirmar no jogo recarga vazia vs parcial e velocidade passiva. Efeito original de quando a nova dispara permanece nativo, incluindo comportamento de cancelamento de recarga.

## Electrical Burn 0.1.13 (2026-11-15)

Efeito original preservado: DamageEvents, grafo de ignicao, linha de chance e feedback nativo nao foram substituidos. Novo efeito somente Gaige: aplicar/reaplicar Shock ou Ignite em inimigo concede .06 de critical damage por Grade por10s, sem stacks. Helper nativo DURATION_Timed, nao rastreado, com PlayerCriticalHitBonus e PlayerMeleeCriticalHitBonus; sem copiar eventos/grafo do proc. Preview TARGET_None separado, duracao fixa e Grade efetivo incluindo COM uma vez.

PRE/POST_UNCONDITIONAL de ApplyStatusEffect compartilhados com More Pep: capturas primitivas filtradas por definicao/autor confirmam efeito novo ou renovado. Tentativa rejeitada nao concede/renova buff; autoaplicacao, aliado e autoria alheia excluidos. Duracao de More Pep restaurada antes de conceder o critico. Nenhuma consulta de status por hit ou alteracao no pipeline de Strength of Five Gorillas.

Estado por WeakPointer/identidade, renovacao de StartTime sem reativacao, fila se manager ocupado e prazo fixo para publicacao atrasada. Snapshot existente da manutencao vincula helper e atualiza COM; nao reler objetos apos callbacks nativos. Expiracao, respec, morte, viagem e disable encerram/invalidam estado. Sem nova busca global, timer ou indicador HUD.

51 testes focados/adjacentes aprovados:15 Electrical Burn,11 More Pep,11 Gorillas,14 fundacao/COM. Incluem rejeicao/reaplicacao, autor, ranks, expiracao, fila, publicacao atrasada, reset durante ativacao e limpeza. Sintaxe/TOML conferidos. Motor/coop pendentes; sem pacote/instalacao. Testar em5/5: aplicar choque/fogo, conferir +30% de critico por10s; reaplicar perto do fim e confirmar renovacao sem stacks.

## Smaller, Lighter, Faster 0.1.14 (2026-11-15)

Dump nativo confirma EmbraceChaos.SmallerLighterFaster, MaxGrade4, WeaponReloadSpeed/WeaponClipSize MT_Scale negativos. BaseModifierValue e PerGradeUpgrade passam a -.15/-.05 respectivamente; preservados constraints, apresentacoes e descricao nativos (reload com sinal invertido na UI). Em4/4:+60% reload/-20% magazine. Registro no suporte COM existente, sem hooks/timers extras; configuracao idempotente com tolerancia float32 e validacao das duas linhas antes de escrever.

16 verificacoes aprovadas: coeficientes/ranks1,4,10,11, troca/remocao COM, estabilidade, asset/layout invalido e14 fundacao adjacentes. Sintaxe valida. Jogo/coop pendentes; sem pacote/instalacao.

## Preshrunk Cyberpunk 0.1.15 (2026-11-15)

Dump confirma EmbraceChaos.PreshrunkCyberpunk: Att_Anarchy_StackCap MT_PostAdd50 em BaseModifierValue/PerGradeUpgrade. Ambos passam a10, preservando cap base de Anarchy, alvo, tipo, constraints e UI nativos. Registro COM na manutencao existente, sem hook/timer adicional. Configuracao valida layout e nao reenvia efeitos estaveis. Validar no jogo +50 acumuLos maximos em5/5 e troca de COM; motor pendente.

## Annoyed Android 0.1.16 (2026-11-15)

Dump confirma AirSpeed TARGET_Pets .07/rank original. Linha preservada; nova linha FootSpeed TARGET_Self .07/rank, atributo confirmado em Fleet nativo. Apresentacao propria GR_GaigeMovementSpeed clonada da nativa, sem sobrescrever stat de Deathtrap; descricao inclui ambos. Copias de rows/formulas antes da escrita, idempotencia e validacao de layout/dependencias. Manutencao COM existente, sem hook/timer novo.16 testes focados/adjacentes aprovados (2Android+14fundacao); sintaxe/TOML validos. Testar +35% movimento em5/5, retirar COM e conferir Deathtrap. Gameplay/coop pendentes; sem pacote/instalacao.

## The Better Half 0.1.17 - preview sem alias de propriedade (2026-11-16)

Usuario confirmou reducao real de cadencia. A correcao anterior clonou WeaponFireInterval para preview; identidade distinta nao garante isolamento: ValueResolverChain continuava resolvendo FireInterval da arma. Esse alias foi removido. Novo GR_MaximumFireRateDisplay e DesignerAttributeDefinition clonado do template nativo Att_Anarchy_StackCap, com ValueName proprio, BaseValue0, resolver de contexto proprio clonado e TARGET_None/MT_PostAdd+.10 porGrade. Nao compartilha nome/estado de Anarchy, nem usa resolver da propriedade da arma. Template e resolver originais nao sao alterados.

Efeito real preservado em WeaponFireInterval negativo -.10 porGrade e curva nativa clamp(2-2*fracaoMagazine,0,1). Configuracao aceita e substitui linha antiga de preview, sem manter dois efeitos de exibicao; falha parcial na criacao deixa efeitos intactos e tenta completar na proxima configuracao.20 testes focados/adjacentes aprovados, incluindo migracao, retry, curva, COM e identidade/resolvers. Sintaxe/TOML conferidos. Ainda requer teste do usuario no motor; reiniciar jogo para remover efeitos da versao antiga. Comparar mesma arma sem pontos e em5/5: cheio sem bonus, metade ou menos mais rapida, UI+50%.

## Strength of Five Gorillas 0.1.18 (2026-11-16)

Consulta real confirmou pendingTrue/registeredFalse, texto/rows melee originais, cinco atributos Received carregados e ReceivedSkillDamageModifier ausente. Grade0 nessa captura; descricao continuava antiga mesmo com definicao/stat presentes. Dump lista o asset, mas existencia no dump nao garante que o pacote o carregou. Engine_classes.h confirma Controller.ReceivedSkillDamageModifier e ModifierStack; nao e nome inventado.

Configuracao agora prepara atributo privado para folhas Received ausentes, baseado no ReceivedBullet carregado, com ObjectPropertyAttributeValueResolver proprio, PropertyName do campo validado e CachedPropertyNone. Nao alterar resolver do template. Cache so apos configuracao completa; erro parcial preserva pending e rows da skill. Sem load_package, busca global ou novas consultas por hit. Confirmacao unica no log quando configurado de fato.27 testes afetados/adjacentes aprovados (13Gorillas+14fundacao), incluindo folha ausente, cache/reuso e falha de construcao. Sintaxe/TOML conferidos; motor pendente. Instalar versao0.1.18 e reiniciar: descricaoDamage, +20% em5/5 somenteGaige e mensagem configurado.

## Electrical Burn 0.1.19 - atributo melee ausente (2026-11-16)

Probe real confirmou skill/statTrue, PlayerCriticalHitBonusTrue com CurrentInstantHitCriticalHitBonus, PlayerMeleeCriticalHitBonusFalse, pendingTrue, registro/helperFalse e descricao original. Assim como Gorillas, uma folha ausente impedia configurar qualquer parte. CurrentMeleeCriticalHitBonus confirmado no header WillowPlayerController e no resolver do dump.

Criado fallback privado GR_MeleeCriticalBonus baseado no atributo de gun crit carregado, mas com ObjectPropertyAttributeValueResolver exclusivo, PropertyNameCurrentMeleeCriticalHitBonus e CachedPropertyNone. Template/gun resolver preservados. Criacao parcial retorna pendente sem editar rows; retry completa resolver. Helper temporario mantem os dois atributos, rankCOM,10s e renovacao sem stacks, com proc nativo preservado. Nenhum pacote carregado ou busca nova porhit; confirmacao unica no log apos configuracao.42 testes focados/adjacentes aprovados (17Burn+11Pep+14fundacao), incluindo ausencia/retry e preservacao do gun crit. Sintaxe/TOML validos; gameplay pendente. Reiniciar com0.1.19 e verificar +30%crit por10s em5/5 ao aplicar choque/fogo.

## Electrical Burn HUD 0.1.20 (2026-11-16)

Indicador visual separado GR_CriticalHUD: SkillDefinition nativo clonado da skill original, SkillIcon original, DURATION_Timed/TrackedTriggered, sem SkillEffectDefinitions, DamageEvents, KillEvents ou BPD. Gameplay helper continua untracked e intacto. Visual so existe com helper de bonus ativo e rank valido; usa expiracao do estado, inclusive renovacao. Primeira ativacao recebe duracao restante; apos vinculo sincroniza Duration10 e StartTimeexpires-10 para reaplicacoes. Nao mostra contagem de stacks.

Alocador consulta registro AvailableTrackedSkills, RemappedSlot, habilidades compradas/ativas, filhos rastreados (incluindo inativos) e icones ocupados; limite11 conforme capacidade nativa, guarda512nos. Modifica somente slot/registro do proprio feedback e aumenta purchased prefix somente quando necessario. Se sem slot, nao desativa bonus. AddTrackedSkill/Activate/Deactivate encerram uso do snapshot; nova manutencao reavalia. WeakPointers revalidam movie/controlador apos limpeza. Confirmacao/correcao de remapeamento antes de ativar evita sobreposicao.

Usa manutencao existente1s, sem hook ou timer novo; inativo retorna antes de consultar HUD. Reset/viagem/respec/morte/disable retiram visual sem trocar efeitos de outras habilidades.48 testes afetados/adjacentes aprovados (6HUD+17Burn+11Pep+14fundacao), incluindo slot cheio, filhos inativos/remap, renovacao e cleanup. Sintaxe/TOML validos. No jogo, aplicar choque/fogo com skill comprada, observar icone por10s, renovar no fim e conferir coexistencia com outros icones; menu/viagem/morte tambem precisam confirmacao. Sem pacote/instalacao.

## Made of Sterner Stuff HUD 0.1.21 (2026-11-16)

Reutilizado sincronizador de HUD temporario e alocador de Electrical Burn, com parametro sterner e estados visuais separados. Feedback GR_ResistanceHUD sob skill original usa icone nativo, Duration7 e Grade1..5 (stack count). Nao usar Grade do gameplay helper: ele e rank*stacks. CustomStackCount aponta atributo privado com SkillAttributeContextResolver.AssociatedSkill=feedback e ObjectPropertyAttributeValueResolver.PropertyName=Grade; ADT_Int, cadeias/configuracao validadas apos escrita. Sem efeitos/eventos de gameplay no feedback.

Mantida logica de7s/5stacks e resistencia. Duracao/renovacao seguem estado existente, UpdateGrade visual apenas quando contador muda. Contador criado uma vez com retry de construcao parcial; sem nova busca de skill por hit. Ambos indicadores reservam slots logicos/remapeados, filhos registrados inativos e icones; sem espaco ocultam apenas visual. Cleanup via WeakPointer e manutencao existente1s, sem hook/timer adicional.52 testes afetados/adjacentes aprovados incluindo contagem1..5 contra helperGrade25, coexistencia comBurn, expiracao, cleanup e idle. Sintaxe/TOML validos. No motor, tomar dano ate5stacks, conferir numero e expiracao7s, renovacao e coexistencia; ainda pendente. Sem pacote/instalacao.

## Anarchy 0.1.22 (2026-11-16)

Dump confirma capbase em SkillDefinitionAnarchy, rowAtt_Anarchy_StackCap TARGET_Self/MT_PostAdd150, PerGrade0; ajustado para50. GunDamagePerStack ConstantAttributeValueResolver_0 .0175->.05 alimenta initializerInit_Anarchy_GunDamagePerStack_Calc do feedback e preview de dano. Precisao usa atributos/initializers distintos (nao alterar). PerGrade do feedback referencia parametroGunDamage em outrasrows, mas Grade nativo do feedback e1; preservadas todas as rows do feedback e grafo, sem reimplementar stacks.

Registro de main/feedback na manutencao existente faz refresh inicial sem hooks/timers novos. Preshrunk continua10/rank, portanto cap100 em5/5. Apenas rowcap da main e parametroGunDamage mudam; config depende de todos assets/layout valido antes de escrever.18 testes focados/adjacentes aprovados (4Anarchy+14fundacao), cap/dano, interacaoPreshrunk COM, idempotencia e falta de dependencia/layout. Sintaxe/TOML validos. No jogo conferir cap50 semPreshrunk,100 em5/5, +5%porstack e perda original deAccuracy. Sem pacote/instalacao; motor pendente.

## The Better Half 0.1.23 - causa nativa confirmada (2026-11-16)

Captura0.1.22 confirmou efeitoWeaponFireInterval em5/5 com Modifier.Value3 no pente8/8,2.5 na metade e2 vazio. ArmaBaseFireInterval.6798000 chegou2.4762797 cheio, com outroScale-.09809897: .6798000*(1+3)/(1+.09809897). Formula antiga resulta2+fracaoMagazine porque o motor aplica BaseValueModeScalesBaseValue ao termo multiplicativo mas acrescenta Offset2 fora da escala negativa. Limites do inicializador nao limitaram o modificador final como o testePython anterior supunha. Isolar preview na0.1.17 removeu alias potencial, mas nao era correcao suficiente da causa real; notas anteriores de preview nao comprovavam causa do slowdown.

Novo atributo privado GR_FireRatePerRank clonado de contextoWeapon do atributoClip, com ConditionalAttributeValueResolver exclusivo. Condicoes nativas: fracao>=1 retorna0; fracao<=.5 retorna-.10; entreesses usa GR_LinearFireRate SetsBaseValue com .20*fracao-.20, sem RangeRestriction. Linha real WeaponFireInterval usa BaseValueAttribute privado e Constant0, InitializationDefinitionNone, emBase/PerGrade; rank multiplica valor ja negativo. Nao ha Offset positivo em inicializadorScalesBaseValue. PreviewDesigner positivo preservado. Caminhos de filhos corrigidos para ponto apos primeiro dois-pontos; reconfiguracao nao duplica resolvers.

Sem novo hook/timer/consulta porhit. Comparadores EComparisonOperator e EOperandUsagePreferAttribute com atributo2None/constante verificados em headers/dados nativos; structs make_struct usam os tiposEngine ja utilizados no projeto.21 testes focados/adjacentes aprovados: curva e condicoes, limite1/5/11, COM, migracao, retry, estabilidade e regressao do intervalo observado. AST/TOML validos. Necessario reiniciar com0.1.23; repetir captura deve mostrar valor0 no pente cheio e-.5 na metade/vazio em5/5, com preview+50%. Motor ainda pendente apos fix; sem pacote/instalacao.

## Evil Enchantress 0.1.24 (2026-11-16)

Usuario definiu6%/rank, como fracao do dano confirmado do disparo, usando a abordagem propria de Immolate como referencia. Substituido InstigatedStatusEffectDamageModifier real por previewTARGET_None .06/rank; SkillTypeKill, DurationTypeInfinite, InitialDuration, constraints e controle nativo de kill nao alterados. Grade efetivo/stateActive validados na instancia cached, sem somar COM e sem timerPython para janela. DescricaoKillSkill e lowerBonusShockDamage atualizadas.

PRE/POST_UNCONDITIONAL de WillowAIPawn.TakeDamage pareiam hits usando apenas identidade/rank/dano primitivos. Bullet/Rocket e subclasses permitidos; skill/status/granada/melee/autoriaalheia/amigosexcluidos. Ajuste ja existente finish_gorilla_damage captura nativeSummaryFinalDamage+DamageDealtToShields uma vez, sem novo hook de captura. EmPOST do hit original revalidar pawn/controller/world/rank e nao emitir se alvo ja morreu. Pegar pipelineShockImpact no emissor, emitir TakeDamage com sourceSkill e DamageCauserNone, zeroMomentum e TraceHitInfo nativos; liberar nofinally se contexto ainda valido. Reset invalidaframes em lugar e cancela scopes, sem usar ator de mundo anterior.

PRE normalizador opera somente quando pipeline/target/owner/tipo exatos correspondem ao scope extra, reivindicado antes de func(args) com prevent_hooking_direct_calls. Apos native body executado retornaBlock+summary em qualquer caminho, nunca recalcula duasvezes. Normaliza fracao exata ja incluindo critico/modificadores do disparo original, sem segundo critico/double-scaling. Preserva nativo0 em imunidade/bloqueio; ajusta consumo de escudo ao summary esperado com rollback se correcao falha. Nenhuma chance de aplicar status garantida foi adicionada. Escopo impede recursao de extras; fonteSkill tambem nao e gun. Pipeline nao correspondente apenas gera erro unico, nunca replay. Sem UObject novo porhit ou scan de skills porhit; quando killinativa, retorna cedo antes de contexto/autor pesado.

63 testes afetados/adjacentes aprovados (8Enchantress+14fundacao+13Gorillas+17Burn+11Pep), incluindo ranks1/5/11, janela nativa ativa/inativa, shield/sourcefinal, imunidade, critico unico, recursion, release/falha/reset e assets pendentes. AST/TOML validos. Gameplay/coop pendentes. Testar5/5: matar inimigo, acertar outro durante janela e conferir hitshock30%, expirar sem matar e confirmar ausencia; comparar COM e tipos de arma. Sem pacote/instalacao; Maya somente lida como referencia, nao alterada.

## The Better Half 0.1.25 - trecho intermediario (2026-11-16)

Usuario confirmou na0.1.24 que o bonus maximo ativa na metade mas nao percebe progressao acima da metade. Isso diferencia o ramo constante do ramoDefaultBaseValue com inicializador aninhado; nao ha nova captura de valores intermediarios para comprovar internamente como esse ramo foi avaliado. Removido caminho de inicializacao aninhada em vez de presumir que o resolverCondicional o execute.

ConditionalAttributeValueResolver agora devolve fracaoMagazine limitada: clip>=1 ->1; clip<=.5 ->.5; defaultBaseValueConstant0+BaseValueAttributeclip, sem InitializationDefinition. Depois SimpleMathValueResolverUsePreviousValue/Mul.20 e UsePreviousValue/Sub.20 produzem .20*clamp(clip,.5,1)-.20. Base/PerGrade leem coeficiente nativo diretamente, garantindo alvo0 cheio, -.05/rank em75%, -.10/rank na metade oumenos. Exemplos5/5:0,+25%,+50%. Preview permanece+50%maximo.

SimpleMath classes/operandos confirmados no header e no resolver de fracaoMagazine nativo. Cadeia e escrita apenas se identidade muda, invalidando assinatura para migrar do ramo antigo. Sem depender de FancyMathematics assets nem criar polling/hook novo.21 testes afetados/adjacentes aprovados: ramos/aritmetica, fracao90/87.5/75/62.5/50/25/1/0%, ranks1/5/11, preview, COM, migracao/retry e estabilidade. AST/TOML validos; medicao intermediaria no jogo ainda pendente apos reiniciar0.1.25.

## Discord 0.1.26 (2026-11-16)

Dump confirma Branch_EmbracingChaos.Tiers2.Skills1=Discord e Tiers5.Skills0=WithClaws. Copiar cada tier/Skills antes de escrever Tiers, trocar somente essas duas celulas; requisitos5/5/5/5/5/1 e Layout preservados. Efeitos/descricao nativos de ambas skills nao alterados.

Ciclo nativoDiscord no BPD deAnarchy: ActivateSkill_130(node86) -> Delay_489(node51) -> CompareFloat_499(node84) -> Conditional_58(node10,Discord_Active) -> SimpleMath_479(node83,-1Anarchy) ->Delay_489. Delayproperty original0 e sobrescrita pela ligacao Delay para VariableData105/BVAR_BinaryMath. Mudar somente Delay nao basta. Validar unico nodeDelay e destinoCompare499, bindingunicoPropertyNameDelay; definirDelay3 e zerar somente node.LinkedVariables.ArrayIndexAndLength in-place. Nao remover linha do ConsolidatedVariableLinkData nem reindexar grafo; nao copiar/substituir BehaviorSequences, mantendo ValueUnion/variaveis opacas intactas. Checkreadback e rollback dos dois escalares em falha. Outras perdas de Anarchy e atrasos487/488 nao alterados.

Sem timer/hookPython novo. Pending reusa configuracao/manutencao existentes; log confirma configuracao.29 testes focados/adjacentes aprovados (Discord/fundacao/Anarchy/Upshot), incluindo sequenciaNoCopy, payload/eventos/conexoes preservados, idempotencia, layout/binding/destino inesperados antes de mutacao. AST/TOML validos. No jogo reiniciar, conferir posicoes e toggleDiscord por reload, perda1stack/3s e bonusoriginais; motor/coop pendentes. Sem pacote/instalacao.

## Potent as a Pony 0.1.27 (2026-11-16)

Usuario confirmou remover vida deGaige. Removida rowHealthMaxValue_Player TARGET_Self e apresentacao original deGaige; rowHealthMaxValue TARGET_Pets .02->.10 Base/PerGrade. Preview privado com NoContextNeeded+Constant0 e TARGET_None.05/rank, sem dependencia de outro asset de atributo. Descricao e lower mostram vidaDeathtrap/transferencia; GradeCOM nativo entra uma vez. Em5/5 +50%vidaDT e25%transferencia.

Deathtrap obtido diretamente via Pawn.MyActionSkill.DeathTrap (dumpDeathtrapActionSkill), validandoMyController/MyWillowPC, mundo, PlayerMaster, bCanBeDamaged eHP. Sem find_all ou consultas deActiveSkills porhit. ReferenciaWeak dePony obtida no snapshot existente. HookPREAdjustDamage ignora alvos que nao saoPawnlocal e frames/transferencias aninhados. Executa native uma vez; apos defesasGaige totalFinalDamage+DamageDealtToShields e dividido por.05*Grade, limitado1 para evitarvaloresnegativos.

Pet recebe instanciaSkill em pipelineemprestado com mesmoDamageTypeDefinition e autor original (incluiNone paraambiente), zeroMomentum. Normalizador de extras extraido daEE como _normalize_expected_hit e reutilizado: aceita pipeline/alvo/autor/tipo exatos, claimed, sem recursion, sem duploCrit/mitigacao, preservando dano0imune. Transferencia so reduz danoGaige apos danoDT confirmado; ausente/morto/invulneravel/imune/pipelinefaltando retornaresultadoGaigeoriginal. Transferencia letal deDT e permitida; proximoHitGaige sempet nao protege.

GaigeHealthDamage eShieldDamage sao escalados proporcionalmente para preservar bypass; restaurar somente fracao de escudo consumida pelo proprio hit, sobre valor atual apos callbacks, sem sobrescrever outro ganho. Framecancelado/reset ou mundo/pet mudando aborta novasoperacoes; WeakPointers revalidados aposnativecallback. Scope/pipeline removidos/liberados nofinally, sem tocar atores de mundo anterior. Nunca replay de dano; aposfuncnative sempreBlockmesmoerro. Em falha nativa/parcial priorizar retorno original e log unico; continua necessaria validacao de interacoes de callbacks no motor.

47 testes afetados/adjacentes aprovados (14Pony+8EE+11Sterner+14fundacao): exemplo75/25,vida/preview/playerHPremovida, COM1/5/11, petsemowner/morto/imune, letalpet, mundo/reset/petdesaparecendo, ambienteautorNone, shieldbypass, mudancaexterna deescudo, releasefalha, nenhuma transferencia semconfirmacao. AST/TOML validos. Testar no motor com/semDeathtrap, vidaDT+50 em5/5, perdaGaige75/DT25, escudos e morteDT; cooppendente. Sem pacote/instalacao.

## Potent as a Pony logs 0.1.28 (2026-11-16)

PONY_DEBUG_LOGGING=True temporario. Inicio/fim deTakeDamage do jogador reutilizam hooks deSterner para amostrar no maximo1hit/segundo, sem hook/timer novo. CapturaWeak daPawn/controller/DT eidentidade; rawDamage/rank/pools anteriores apenas nohitamostrado. NoAdjustDamage registrar danoantes, pedido, transferencia confirmada e parcelaGaige; noPOSTTakeDamage medir pools apos aplicar dano.

Prefixo [GaigeRebalance][PonyTransfer], record comresult(transferred/not_redirected/transfer_not_confirmed/blocked_or_zero_damage), rank/share_percent, damage_before_transfer, gaige_damage, requested_transfer/confirmed_transfer, gaige_hp/shield beforeafter, gaige_pool_loss, deathtrap_hp/shield beforeafter e deathtrap_pool_loss. DTdestruido aparecegone; ausenteunavailable. Exemplo5/5 sourcefinal100: gaige_damage75, confirmed_transfer25, perdasreais75/25 se nao houve regen/gate/overkill/outrocallback. Nao confundirraw_incoming comdamage_before_transfer posdefesas. Deltas reais podem diferir por gating, cura, morte ou overkill e sao medicao, nao assercao de conservacao em todos os callbacks.

Amostras suprimidas nao fazem leituras extras deHP; skillnaoalocada/debugoff nao consultampools. Desativarconstant para cessarlogs e essas leituras; depois removerinstrumentacao ao concluir verificacao. Frame pareado e cancelado in-place noreset, sem acessarator de mundo anterior. Diagnostico e exception-isolated, nao participa de decisoes de dano; falha do logger nao pode fazer rollback/replay.32 testes relevantes aprovados (7logging+14Pony+11Sterner), incluindo exemplo calculado+medido, sampling/idle, DTausente/falha, reset e loggerexception. AST/TOML validos; leitura real no jogo pendente apos atualizar0.1.28. Sem pacote/instalacao.

## Make It Sparkle 0.1.29 (2026-11-16)

Infusao original, efeitos, restricoes, icone e grafo nativos preservados. Novo preview separado mostra +40% fixos e8s, sem aumentar com ranks extras. Acerto elemental confirmado pelo AdjustDamage (vida ou escudo) de Pawn.MyActionSkill.DeathTrap marca inimigo; valida autor, PlayerMaster, pet exato, mundo e contexto local. Tipos nativos aceitos: Incindiary, Shock, Explosive, Corrosive, Amp/slag; excluir Impact, Healing eUnknown. Tentativa sem dano nao marca.

Marca renovavel por8s deTimeSeconds, sem empilhar, WeakPointer por alvo e identidade do contexto. Lookup direto no dano daGaige; aliados eDeathtrap excluidos. Usar mesmos scopes ReceivedDamage deGorillas, preservando imunidades e cleanupfinally; combinacao (1+.04*rankGorillas)*1.40, nao soma. Bypass deFFYL deGorillas permanece; marca pode beneficiar Gaige emFFYL. FramesPRE/POST pareados e invalidados in-place noreset.

Sem hooks/timers adicionais, sem find_all ou consultas deActiveSkills porhit. Fonte vem do snapshot existente; gate barato de autor antes de contexto/rank. Limite128marcas; limpeza na manutencao existente de1s, respec/reset/mudanca de mundo. Logs unicos de configuracao/primeira marca; PONY_DEBUG_LOGGING permaneceTrue por pedido.

57 testes relevantes/adjacentes aprovados (15Sparkle,13Gorillas,14fundacao,8Enchantress,7Ponylogging), AST/TOML validos. Testar no jogo: alocarSparkle, infundirDT, deixar dano elemental acertar inimigo e comparar disparos equivalentes daGaige antes/durante/depois8s; renovar comnovo acertoDT. Confirmar log de primeira marca. Validacao real ecoop pendentes; sem pacote ou instalacao.

## With Claws - 4% por Anarchy (2026-11-16)

Usuario confirmou4% por acumulo, nao porrank. Dump nativo: Att_Anarchy_MeleeDamagePerStack:ConstantAttributeValueResolver_0=.006 alimenta preview TARGET_None daWithClaws e Init_WithClaws_MeleeDamagePerStack_Calc usada porWithClaws_Active. Alterar somenteConstantValue=.04; preservar formula baseada emAnarchy, grafo, ataques, cura econsumo. Pending/retry e registroCOM existentes para principal/ativa; semhooks ou pollingadicional. Conferencia focada de dependencias, estabilidade ecoeficiente, AST/TOML e testesAnarchy/Discord/fundacao; validacao no motor pendente.

## 2026-11-16 - Gaige Shock Storm: raio x2 e dano x1.5

Dump nativo confirma proj?til compartilhado por Gaige/Deathtrap e Behavior_CauseDamage_6: RadiusFormula220->440. Grafo fornece DamageFormula/StatusEffectDamage por bindings a cada pulso; nao substituir calculo nativo por dano fixo. Reutilizar hooksPRE/POST deCauseDamage e scopes deElectricCherry para multiplicar BaseValueScaleConstant por1.5 somente duranteApplyBehaviorToContext, restaurando nofinally/POST e reset, sem multiplicacao cumulativa. Preservar nivel/rank, gatilhos, duracao2.75s, intervalo.25s, chance de status e visual. Sem hook/timer ou scan novo. Configuracao aguarda assets e escreve raio so quando muda. Quatro testes especificos mais Cherry/fundacao adjacentes; AST/TOML conferidos. Validacao real no jogo pendente; sem pacote/instalacao.

## Deathtrap damage progression 0.1.30 (2026-11-16)

Bonus linear b(stage)=.15+1.35*(clamp(stage,1,90)-1)/89; fator final1+b. Stage vem dePawn.GetGameStage daGaige, incluindoOP como no escalamento deAxton; nivel80OP10=90. Aplicado sobre dano calculado pelo jogo, sem substituir curva global ou modificar DamageFormula de ataques. Assim mudar scalerglobal preserva percentuais15..150%.

Preparar seis atributos ReceivedDamage viahelper existente, independentemente de pontos emGorillas/Sparkle. Snapshot da manutencao1s existente cacheia Weakcontroller ebonus. AdjustDamage existente valida autor.Pawn.PlayerMaster e pet exatoMyActionSkill.DeathTrap, vivo/mesmomundo/inimigo; usar scopes deReceivedDamage para melee, projeteis, elemental, status eskill. Gaige/aliados/outrosNPCs nao ganham esse bonus. Gorillas eSparkle continuam exclusivos daGaige. Respeitar imunidade0, proteger nestedhits e removermodificadores noPOST/reset. Semhook/timer/find_all/ActiveSkills adicional porhit.

61 testes relevantes/adjacentes (5progressao,13Gorillas,15Sparkle,14Pony,14fundacao) aprovados, incluindo extremos/clamp/linearidade, seisfontes, nenhuma skillbonus alocada, dono/pet incorreto, reset/nesting/imunidade. AST/TOML validos. Validacao real de ataques/marcacoes no motor e coop pendentes; sem pacote/instalacao.

## Deathtrap ability inheritance 0.1.31 (2026-11-16)

Dump: Clap Behavior_Explode_17 DamageFormula usa Init_DeathtrapNonWeaponDamage*5.2/sourceSkill. Stare FireBeam_2 DPS usa mesmoInit*2.5/sourceSkill. OneTwoBoom AIThrowProjectileAtTarget_11 ChildProjectileBaseValues ProjectileDamage usaInit*6.2 eProjectileStatusEffectDamage usaInit*1; explosoes14/15 mantemsourceGrenade. Esses caminhos nao consultam InstigatedMeleeDamageModifier. Controller nativo temcoeficiente1; atributo resolve Controller.InstigatedMeleeDamageModifier. Init_DeathtrapMeleeDamage nativo calcula baseNonWeapon+3.5*InstigatedMeleeDamageAddedBuff.

Criar wrapper privado UPSHOT_ROBOT:GR_DeathtrapAbilityDamage com ValueFormula=(Multiplier=atributoMeleeModifier,Level=Init_DeathtrapMeleeDamage,Power=1,Offset=0). Resultado(baseNonWeapon+3.5*roid)*coeficienteMelee. Trocar somente Initializer das quatroformulas acima, preservando constantes/scales, chance de status, raio, fonte/elementos/grafo. Nao alterar Init compartilhados, nao mudar sourceSkill/Grenade paraMelee e nao multiplicar os mesmos bonusesnovamente nopipeline. Assim Upshot eoutrosbonus melee doPET entram, modificadores gerais/elementais seguemnative, progressao15..150% entra uma vez no scope existente. Bonuses exclusivos deGaige nao sao transferidos.

Pending separado aguarda assetsDeathtrap carregarem; valida payloads/initializers antes de editar. Aplicacao idempotente sem wrappingrecursivo, semhook/timer/scanextra. Inicializador diferente de nativo/privado reporta conflito em vez de sobrescrever semavaliacao.51 testes relevantes aprovados (4heranca+5progressao+13Gorillas+15Sparkle+14fundacao), AST/TOMLvalidos. Motor/coop pendentes: comparar Clap/Stare/Orb com/sem bonuspet, incluindoUpShot, testar detonacao por tiro eDoT, confirmar configuracaolog. Sem pacote/instalacao.

## Interspersed Outburst 0.1.32 (2026-11-16)

Dump confirma loopDelay3081.8s com bindingDelay(16) eDamage35 com bindingStatusEffectChance(31) aposContext/Target/Damage(28..30). SimpleMath141 originalmenteNoChangeA=floatVariable5(0), Result=AttributeVariable7(stacks): zera todos. Trocar somenteConsolidatedLinkedVariables[6]5->7 (A passa a ler proprioatributo), OperationSub eB1; Result/context/resolvers existentes preservados. Delay=.7 eponteironode6LinkedVariables0 desliga apenasbindingDelay. NodeDamage7 LinkedVariables start28len4->len3 removeapenas chance, nao mudarDamageFormula ou seu binding(30)/InitDamageCalc. Nao copiarBehaviorSequences/VariableData opacos. Guardsvalidamnodes/indices/nomes antes de editar.

Chance passa a BaseValueAttribute=InventoryAttributeDefinition SkillGradeModifiers.InterspersedOutburst, resolverGrade daSkill principal, scale.04,const0,semInit. ContextPlayer nativo preservado. Sem operandostacks, incluiCOMnativo uma vez. Previewprivado TARGET_None .04Base/.04PerGrade, lowerSlagChance+interval.7, preservarrowsnativas rankDamage/cap5. MainDescription esclarece consumir1 e chanceporrank. UI/HUD/feedback/gatilhosShotAnEnemy preservados; novo comportamento segue agendamento eeventos nativos, requer verificacao real de armas com multiplosprojeteis e tirosrapidos.

24 testesfocados/adjacentes aprovados (5Outburst+5Discord+14fundacao), AST/TOMLvalidos. Semhook/timer/scan novo. Motorpendente aposreiniciar:5stacks->4aposativacao, gerar1por.7s semacertarinimigos, comparar20%slag em5/5 com1ou5stacks, COMrank10=40%, dano/HUDnativos. Sem pacote/instalacao.

## Separate ability progression 0.1.33 (2026-11-16)

Usuario separou Clap/Stare/OneTwoBoom: bonusA(stage)=.40+2.60*(clamp(stage,1,90)-1)/89. BonusB dos outros ataques permanece.15+1.35*t. Como quatro payloads usam wrapperprivado e pipelinepet aindaaplica1+B, ajustar apenas scale doMultiplier dessewrapper para (1+A)/(1+B). Resultado(base+roid)*Melee*coefAtaque*ratio*(1+B)=(base+roid)*Melee*coefAtaque*(1+A). Nao multiplicar ambascurvas: OP10ratio4/2.5=1.6, final4x, nao10x. Nivel1ratio1.4/1.15,final1.4x. Basenativa/global eflatroid permanecem noInitMeleeinterno.

WeakPointer daInitprivada cacheado aposconfig; ratioatualizado na mesma manutencao1s delevelbonus, somente se mudou. ResetrestauraScale1 e limpaWeak antes de retirarbonusbase; nao escreveatores antigos. Nenhumhook/scan ou leituraextra denivel porhit. Projetil/DoT usam payload calculado nacriacao comratio dessaetapa; validar no motor.26 testes focados/adjacentes (7heranca+5progressao+14fundacao) aprovados, AST/TOMLvalidos. Conferemlinearidade/clamp, quatroformulas, naoacumulacao dascurvas,roidpreservado, estabilidadewrites e reset. Gameplay/coop pendentes; sempacote/instalacao.

## Buck Up 0.1.34: capacidade e pesquisa de comportamento (2026-11-16)

Implementado somente +20% passivo paraGaige: nova rowShieldMaxValue TARGET_Self MT_Scale Base.20,PerGrade0, a partirrank1. Preservar rowTARGET_None original que apresenta Att_Energize_PercentageOfShieldsRestored, grafos, icones e MaxGrade1. Apresentacao clonada GR_ShieldCapacity, sinalpositivo, valorsoemlower. RegistroCOM/manutencao existentes; retrydeasset e idempotencia, semhook/timer novo.14 testesfundacao mais conferencia dirigida de20%fixo emranks1/5/11, preservacaorow/restore, dependenciasfaltantes/estabilidade aprovados. AST/TOMLvalidos; capacidade real no motor pendente.

Pesquisa apenas, sem edicaoAI: NodeList6 deWillowAIDef_DeathTrap eChargeShields(Buckup), CanRunIfFlagExpressionEvaluator16 exige Flag_ChargeShields E Flag_Target_IsFriendly. Action_FlyAnimAttack18 usa Anim_DeathTrap_ChargeShields, Range512..1024, CheckRate.1. FriendlyTargeting temCanTargetIf=None e StopTargetingIf=None, priorizaOpinionFriendly comWeight100, tambem considera distancia/exposicao/alvoanterior. Isso sugere que distancia/priorizacao/reutilizacao de alvo podem afetar consistencia; nao prova causa de bug no jogo atual.

AnimChargeShields aciona ActivateSkill127 -> Skill_ShieldBoost_Player noalvo, FireBeam83 usa healingNoDoT e DPS0; recarga efetiva e helper com ShieldPassiveRegenerationRate=2*ShieldOnIdleRegenerationRate. Helper eInfinite, OnServerStop/2.90s desativam226 e removem HealPlayer. Futuracorrecao precisa validar alvo vivo/escudovalido/opiniaoatual/owner ou aliado antes de ativarhelper/beam, evitar verificacao so de flagcacheada; encerrar helper eminterrupcao/morteDT/trocaarea para nao deixar regenpresa. Proposta: guardasrestritas aessesdoiscomportamentos, depois ajustar selecao/prioridade/alcance nativos mediantecaptura. Semvarredura global ou sustituirtodaIA. Maisconsistencia absoluta nao esta demonstrada sem testes no motor/coop.

Fontesprimarias: dumpslocais e headersSDK consultados; notaoficial deatualizacao informa correcao deDeathtraprecuperarescudoinimigo. Registro Steam: https://store.steampowered.com/oldnews/9711?l=norwegian ; suporteGearbox lista oproblema historico: https://support.gearboxsoftware.com/hc/en-us/categories/200330410-Borderlands-2 . Nenhumcodigo deoutromod adotado.

## Shock Storm 0.1.35 (2026-11-16)

Raio anterior440 aumenta50% para660 unidades (3x nativo220). Valor absoluto evita multiplicacao cumulativa em retry. Em SkillDefinition principal, copiar KillEvents e EventConstraints, alterar somente bMustBeCriticalDamage=False; preservar EventName="Killed an Enemy with Crit" porque o grafo usa esse identificador, EventType, demais restricoes e todo BPD. Nao editar ShockStorm_ActiveOnRobot: kills de Deathtrap continuam iguais. Descricao superior agora diz Killing an enemy, sem exigir critico.

Dano permanece com scope1.5x de impacto/DoT implementado anteriormente; sem novo aumento, hook ou consulta por kill. Duracao/intervalos intactos. 31 testes relevantes/adjacentes (5Storm+12Cherry+14fundacao) aprovados: raio660, idempotencia, kill semcritico mantendo nome/condicoes, damage/nesting/reset e dependencias ausentes. AST/TOML validos. No jogo testar kill nao critica daGaige e kill deDT, cobertura maior e dano igual a versao anterior. Sem pacote/instalacao; validacao real pendente.

## Discord / Electrical Burn / With Claws / Smaller 0.1.36 (2026-11-16)

Discord: resolver nativo Att_Discord_FireRate:ConstantAttributeValueResolver_1 -.25->-.65 (preview OppositeSign nativo); main regeneration preview Base.05, PerGrade0; Active regeneration HealthMaxValue_Player*.05, PerGrade0. Adicionar PlayerCriticalHitBonus MTScale .40 fixo, TARGET_None no main eSelf noActive, lowerstatpositivo. Accuracy e demaisrows/constraints/BPD intactos; swap/toggle/Delay4893s nao mudam. Pending de bonus separado da configuracao de layout/decay, registrar main+Active no refresh existente para evitar bonus fora da ativacao.

ElectricalBurn BURN_CRITICAL_PER_RANK=.08, tanto gun/melee do helper quanto preview COM. Preservarproc nativo,10s/renovacao/HUD. Normalizar helper retido ao reconfigurar (evita preview8% com efeitoantigo6%) e registrar helper no refresh existente, sem consulta adicional de ActiveSkills nohit. Teste especifico de migracao6->8 e idempotencia.

WithClaws: usuario confirmou1% porAnarchy, nao porrank. Row TARGET_Self MTScale WeaponSwapTimeMultiplier usa BaseConstant0+DesignerAttribute Att_Anarchy_NumberOfStacks, Scale-.01; PerGrade0. Coeficiente negativo segue atributo nativo deQuickDraw para aumentarvelocidade, sem calculo/pollPython do contador. Contextos automaticos nativos atualizam efeito. Apresentacao informa+1%porstack e frase superior semnumero; meleeconstant.04 eActive/cura/consumo preservados. Smaller passaWeaponClipSize-.02 Base/PerGrade, reload-.15 unchanged.

43 testes relevantes/adjacentes aprovados (ElectricalBurn/HUD/Discord/fundacao), maischecks dirigidos Discord65/40/5 preservandoaccuracy e main/active, Claws0/1/50/100stacks/idempotencia, Smaller-2% e reloadinalterado. AST/TOMLvalidos. Nenhumhook/timer/scan global novo; validacao no motor e coop pendentes apos atualizar/reiniciar0.1.36. Sem pacote/instalacao.

## Outburst cap / elemental passives 0.1.37 (2026-11-16)

Usuario confirmoucapTOTAL25 em5/5, nao25extras. PreviewcapnativeWeaponDamage passaBase5/PerGrade5. CompareFloat106 noNode3 doBPD controla maxgeracao: manterValueA(stacks), start10len2->len1 removeapenasValueBfloat5. Weakref doComparecacheado aposconfig; _update_outburst_cap usa5*_effective_ranks[OUTBURST] aposatualizar snapshot existente, setValueB apenas semudou. Sem consultaSkillManager extra/timer/hook/contadorporhit. Rank0cap0, rank5cap25, rank11cap55. Rankreduzido impede geracaoacimadonovolimite; nao apaga ac?mulos existentes adicionalmente. ChancecontinuaGrade*.04, DamageFormula ebindingsintactos, .7s/consumo1/HUDnativos.

OneTwoBoom: adicionar duasrowsTARGETSelf MTScale .15Base/0PerGrade para InstigatedShockDamageModifier eInstigatedShockStatusDamageModifier. Clap: rowSelf .20Base/0PerGrade InstigatedExplosiveDamageModifier. Sao passivos daGaige, nao aumentos adicionais exclusivos doPET. PreservarrowsoriginaisTARGETNone, grafos/ataques, progressaoDeathtrap ebonusroid. Lowerstat+15Shock/+20Explosive, upperfrasessemnumeros. Registro econfigidempotentes no fluxo existente.

TestesfocadosOutburst/fundacao e adjacentesDeathtrap, maischecksdirigidos: capreal/preview ranks0/1/2/5/10/11, reset/estabilidade/chance/danopreservados; passivosSelf fixos15/20, shockimpact+DoT, semdobro porrank, grafosnativos/rows/idempotencia/dependenciasfaltantes. AST/TOMLvalidos. Gameplay/coop pendentes aposreiniciar0.1.37; sempacote/instalacao.

## Typecast Iconoclast 0.1.38 (2026-11-16)

Pedido: ganho normal1Anarchy ->segundogarantido +chance10%*Grade de terceiro. Dump mostramain .06/rank DesignerAttributeChance e feedback nativo. GrafoAnarchy compartilha muitoscalculos, perdasDiscord/FFYL e ganhos: nao alterarValueUnion/VariableData ou inferir identidade de atributo por indice oculto. QuatroSimpleMath positivos nativos465/467/471/474 sao candidatos; hooksPRE/POSTApplyBehaviorToContext filtram enderecoscacheados, fonteTypecastWeak, owner/context e mundo. Ler DesignerAttributeAnarchy antes/depois e agir somente se delta realconfirmado+1. Perdas, zerar, outroscalculos e ganhos emlote(incluiRationalAnarchist) nao sao multiplicados.

MainChanceeffect viraTARGETNone Base.10/PerGrade.10 para preview; remove a rolagem antiga aplicada aoDesignerChance(base0), evitando extrasduplos. Nativegrafo/variaveis intactos. Ownroll uma vez porganho: extra1+Bernoulli(min(1,.10*rank)), rankefetivominPRE/POST. Cap lido deAtt_Anarchy_StackCap (incluiPreshrunk); SetAttributeBaseValue(owner,min(cap,current+extra),False) via API herdada deAttributeDefinitionBase, confirmadaheaders. GetValue pode retornar(value,ResolvedContext), tratar tupla. Nao repetirSetter emfalha. Flagreentrancia duranteSetter eframescanceladosinplace noreset impedemcascata/mundoantigo.

Adicionados2hooks deevento, ambos saem cedo semleituras quando habilidade ausente ou comportamento fora dos4. Somenteeventos candidatos fazemleiturasO(1), semPlayerTickextra/find_all/consultaSkillManager porganho. FonteGrade capturada no mesmo snapshotActiveSkills existente, semsegundavarrredura. Contador/HUDAnarchy segue atributo nativo; flashdeFeedbackTypecast do antigo ramoaleatorio nao e reproduzido manualmente. Validar no motor os eventosApplyBehaviorToContext antes de afirmar confirmacaoreal.

31 testesfocados/adjacentes aprovados (8Typecast+4Anarchy+5Discord+14fundacao): segundo/terceiroprobabilidades5/10/11, limite ecap, perdas/bulk/unrelated, setterreentrante/falha, ownership/reset/idle, preview/migracao idempotente. AST/TOMLvalidos. Motor/coop pendentes: alocar1/5/10ranks, gerarAnarchy porreloadvazio/kill, comparar contagem2ou3, testar perto cap eDiscord consumindo. Sem pacote/instalacao.

## 2026-11-16 - Gaige0.1.39: Shock Storm volta ao gatilho original

Restaurar bMustBeCriticalDamage=True explicitamente mesmo sobreFalse da versao anterior. Preservar EventName interno/BPD/condicoes e otriggerDeathtrap, raio660, danoimpacto/DoT1.5x e timings. Descricao/publicdocs atualizados. Teste migraFalse->True comcopia segura/idempotencia eadjacentesCherry/fundacao; AST/TOMLvalidados. Objetivo: reduzir frequencia de efeitos, performance real nao medida. Sem pacote/instalacao.

## 2026-11-16 - Pesquisa: Gaige Death From Above (sem implementacao)

Dados primarios consultados no dump nativo: GD_Tulip_Mechromancer_Skills.EmbraceChaos.DeathFromAbove e seu BPD; Projectiles.DeathFromAbove_Projectile/Behavior_CauseDamage_7; PhysicsStateExpressionEvaluator_0 e SkillExpressionEvaluator_0; DeathFromAbove_Feedback. Versao atual Gaige0.1.39 ainda nao configura esta skill. Nenhum arquivo Python ou valor de gameplay alterado nesta pesquisa.

Gatilho real: evento Shot Enemy, restrito a Bullet/Rocket, exige PhysicsState=PHYS_Falling e feedback NotRunning. O evento melee declarado naSkill nao tem entrada correspondente nesseBPD. Checar quantidade suficiente deAnarchy, criarproj?til no inimigo, subtrair custo e ativarFeedbackTimed2s. Feedback controla intervalo interno2s; proj?til geraefeito eCauseDamage apos.05s, nao uma tempestadeperiodica. Previewrank de dano econsumo usamBase1/PerGrade1: custo1/2/3/4/5 porrank1..5, COMseguemrank. OsdefaultsA/B4 eDamage368.738770 no dump nao sao constantes confiaveis de custo/dano: bindings os sobrescrevem.

CauseDamage: fonteWillowDmgSource_Skill, elementoExplosive, Radius500 unidades, bInflictRadiusDamageTrue, bDisableRadiusDamageFalloffTrue, bSkipTraceTestTrue, bCanDamageFriendliesFalse. Nao tratar comogranada pelo simplesformatoexplosivo. DanoRanklinear na referencia publicada; numero deAnarchy determina elegibilidade/custo, nao multiplicador GunDamage daexplosao. PhysicsFalling detecta estadodequeda, nao intencao de saltar: knockback/bordas podem habilitar semsalto voluntario (inferencia pelo evaluator, ainda semmedicao nos testesatuais).

Referencia externa de dados: Lootlemon https://www.lootlemon.com/skill/gaige-deathfromabove publica D=P*1.13^L*(8+.16L), comOP como nivel. Formula e referencia do jogo padrao, nao medicao da sessao com escalador global/patches; bindings opacos do dump impedem deduzir todos os operandos do proj?til so pelo texto. Dump deInit_PlayerSkillDamage confirma cadeia com UniversalBalanceScaler eGameStageViaGetGameStage, mas verificar caminho/resultado real antes de afirmar valor para1.05 ouproblema deOP. Nao adotar numero fixo368.738770 como dano base.

Interacoes esperadas pelo codigo/tipo: novoClap20%explosivo eGorillas4%generico/rank devem beneficiar explosao daGaige; bonusdearmaAnarchy ebonuscritico nao aumentam diretamente essa fonteSkill. Bonusgrenade nao aplica automaticamente. Skill nao e ataqueDeathtrap, logo nao recebe curva15..150 ou40..300 dessas habilidades. ComAnarchy5%GunDamage/stack no mod, gastar5stacks em5/5 remove25pontospercentuais deGunDamage aditivo, nao25%do dano final. Isso torna o custo relevante com capbase50.

Melhorias viaveis sem aumentar volumevisual: manter intervalo2s e raioinicial, melhorar dano com progressaopropria queacompanheescaladorglobal, reduzir custo ou fixa-lo em1/2, e validar saltointencional/altura minima apenas noevento deacerto. Custo/raio/dano/cooldown sao pontoslocalizados; filtrodejump maisestrito exige investigar estado/input/evento apropriado. Preservar skill-level scaling eCOM, impedir recursao daexplosao e gasto semnova, nao copiar arraysVariableData opacos. Perfilreal e implementacao ficaram para uma proximaetapa. Sem testesdegameplay/suites por ser pesquisa.

## 2026-11-16 - Gaige0.1.40: Death From Above implementada

Pedido: criticos daGaige, dano4x, custo1Anarchy emqualquerrank, cooldown5s. MainDamageEventShotEnemy passa a constraintCritTrue semfiltrosfonte/elemento/OneShotKill (incluiMeleecritico). PreservarEventName interno. ApenasEventOutputdestino1->3 ignoraPhysicsFalling e mantemConditionalFeedbackNotRunning. FeedbackTimedInitialDuration2->5 controla cooldown semtimerPython.

GatecustoCompareFloatNode0: ValueB1 e rangeLinkedVariables start2len2->len1, mantemValueAstacks. ConsumoMathNode2: B1, copiarConsolidatedVariableLinkData9(Result) para8(B), range7len3->len2 deixaA+Result. Nao reescreverVariableData/ValueUnion ouwholeBehaviorSequences. PreviewcostWeaponClipSize Base1/PerGrade0, inclusiveCOM11.

Dano: novoenderecoCauseDamage7 reutilizaPRE/POSTCauseDamage deCherry/Storm. SoDamageFormula.BaseValueScaleConstant recebe4 duranteApply, aposbindingsnativos de dano/nivel/rank; restaurar noPOST/reset eevitar16xemnested. Nao usar368.738770dodump como base; manterSkillExplosive, raio500, demaisbonus e curvaglobal. 4x e400%original(+300%), nao+400%. Nenhumhook/scan/timer novo; hookcount19.

44 testes relevantes (DFA5+Storm5+Cherry12+Typecast8+fundacao14) aprovados, AST/TOMLvalidos. Cobremcritsemar/gatefeedback, custo1em1/5/11, copiaseguraEventConstraints/links, quatrovezesrestaurado/nesting/reset, assetsfaltantes/layoutinesperado. No motor aposreiniciar0.1.40: criticoschao/ar ativam, naocriticosnaoativam, custa1 e aguarda5s, medir danoexplosao; coop/performance real pendentes. Sem pacote/instalacao.

## 2026-11-16 - Gaige0.1.41: dano individual de Interspersed Outburst

Usuario identificou que DamageFormula nativa ainda multiplica pelos stacks guardados, embora consumo novo seja1. Pedido: cada stack gastar soseupropriodano, valendo3x. ReusarCauseDamagePRE/POST existente: cacheenderecoBehavior_CauseDamage35 eWeakDesignerAttribute Att_InterspersedOutburst_NumberOfStacks. NoPRE especifico, args.ContextObject ePlayer doBPD; GetValue nessecontexto antes do consume141 (que ocorre depoisdoCauseDamage) leN. Escalar somenteDamageFormula.BaseValueScaleConstant por3/N. PortantoDnovo=3*DtotalN/N; preservanivel/rank/globalscaler eoutroscoeficientes jaembutidos, removendoapenasproporcao da quantidadeguardada. Nao substituirbindings opacos nem setarcontadortemporariamente.

Restauraformulaoriginal noPOST/reset; nestednaomultiplica novamente. N<=0/refausente/contextofaltando retorna semnormalizacao paraevitardivisao invalida. ChanceStatusEffectChance=.04*Grade permanece independente deN; consumo1,cap5*rank(25em5/5), geracao.7s/HUDpreservados. Upperdescricaosemvalores, lowerPerStackDamageRank ex3. Logdeconfigatualizado, semlogporhit.

46 testesfocados/adjacentes aprovados (Outburst10+DFA5+Storm5+Cherry12+fundacao14), AST/TOMLvalidos. Modelodanonativoporstacks para1/5/25/55 eperUnit8/100/15000 resultamesmo3*perUnit; formulae chancepreservadas apos scope, semdobronested, resetlimparefs, contador0/contextofaltante semerro. Nenhumhook/timer/scan novo; apenasumaGetValue no comportamentoIOcorreto. Motor/coop pendentes aposreiniciar0.1.41: comparar hits equivalentes com1/5/25guardados e custo1, medindoSlagDamage emnivel/rank/targetiguais. Sem pacote/instalacao.


## 2026-11-16 ? Gaige 0.1.42: Interspersed Outburst por disparo

Pedido: elevar o multiplicador individual de 3x para 5x e consumir no m?ximo um ac?mulo por disparo, independentemente de pellets/proj?teis ou custo de muni??o.

Implementa??o: normaliza??o tempor?ria do dano nativo por `5 / ac?mulos antes do consumo`; identificador compartilhado entre FireAmmunition/SharedFireAmmunition/ExtraFireAmmunition aninhados da mesma arma. InitStats associa proj?teis ao identificador do disparo; filhos conhecidos herdam o identificador do pai, sem atribuir proj?teis desconhecidos ao tiro mais recente. O primeiro evento de dano eleg?vel permite a fila nativa de Outburst, os demais do mesmo disparo s?o bloqueados. Marcadores de impactos confirmados por AdjustDamage preservam a ordem de eventos do BehaviorKernel que ocorram ap?s TakeDamage. Eventos s?ncronos j? tratados n?o deixam marcadores duplicados.

Estabilidade/performance: refer?ncias fracas, limites de 16 armas/512 proj?teis/512 marcadores, valida??o de dono/mundo, invalida??o de disparo bloqueado e limpeza no reset. Sem busca global de atores ou nova manuten??o peri?dica. Refer?ncia da skill aproveita o snapshot existente. Objetos nativos inv?lidos s?o tratados com mensagem de erro deduplicada; eventos sem origem rastre?vel n?o consomem ac?mulos.

Verifica??o: 60 testes offline aprovados (outburst_shots, outburst, typecast, cherry, dfa e foundation); cobertura de m?ltiplos pellets/alvos, disparos separados, proj?teis atrasados/filhos, eventos postergados, disparos bloqueados, reset, caminho inativo e limites dos caches. Sintaxe Python e metadados TOML conferidos. Cap por rank, gera??o de 0.7 s e chance de slag por rank preservados.

Pendente no jogo: com Outburst acumulada, testar shotgun e arma com custo superior a uma muni??o por tiro; cada disparo que ativar Outburst deve gastar somente um ac?mulo. Repetir com proj?teis lentos e v?rios inimigos. A ordena??o real de eventos do motor ainda exige essa valida??o; testes com mocks n?o a comprovam. Nenhum pacote gerado ou instalado.


## 2026-11-16 ? Gaige 0.1.43: Outburst, Death From Above e Anarchy

Outburst usa `2 / estoque anterior` no escopo nativo de dano e cap de 3 por rank efetivo (15 em 5/5). Preservado o identificador por disparo, o custo m?ximo de um ac?mulo, intervalo de 0.7 s e chance de slag por rank. DFA usa fator 5 e raio fixo 750 (nativo 500, +50%), mantendo custo 1 e feedback de cooldown 5 s; multiplicador e cooldown continuam ausentes da descri??o inferior.

Pesquisa local: dumps nativos de Anarchy e headers confirmaram o decremento `Behavior_SimpleMath_475` (A=-1) e `Engine.Controller:IsInCombat(bForceCheck)`. O grafo separa o dreno de Discord em `_479`. A prote??o compara o endere?o nativo cacheado, valida contexto local/autoritativo e consulta `IsInCombat(False)` somente quando o decremento da recarga tenta executar. Fora de combate retorna Block, interrompendo essa cadeia de perda; personagens feridos/mortos n?o recebem a prote??o. N?o congela o atributo global de Anarchy nem devolve ac?mulos ap?s outros custos. Endere?o limpo em reset. Falhas de contexto s?o registradas uma vez e preservam o comportamento nativo. Sem novos hooks, polling, snapshots de skills ou buscas globais.

Valida??o: 71 testes focados/adjacentes aprovados (Outburst, disparos de Outburst, DFA, Anarchy, Typecast, Discord, Cherry e foundation). Incluem curvas por rank, normaliza??o sem acumular multiplicadores, raio idempotente, recarga fora/dentro de combate, ramo de Discord separado, estado ferido, outros jogadores e reset. Sintaxe Python e TOML v?lidos. Pendente no jogo: recarregar parcialmente com Anarchy fora de combate e comparar o estoque antes/depois; repetir em combate para confirmar a penalidade, testar Discord e a explos?o de DFA. O diagn?stico offline n?o comprova os contextos emitidos pelo motor na sess?o real. Nenhum pacote gerado/instalado.


## 2026-11-16 ? Gaige 0.1.44: revers?o de Anarchy e gera??o de Outburst

A prote??o de Anarchy da 0.1.43 falhou no teste relatado pelo autor. Removidos helper, endere?o cacheado, depend?ncia SimpleMath_475, ramo do hook e descri??o alterada. Retornam perdas nativas por recarga; demais ajustes de Anarchy permanecem.

Outburst: configura??o j? fixava o Delay em 0.7 s, sem f?rmula por rank. Ciclos nativos paralelos ap?s mudan?as de classe s?o hip?tese, n?o causa comprovada por captura. Mitiga??o pontual: identificar o incremento Behavior_SimpleMath_143 (node 8), fixar A=1 e manter somente os bindings B/Result (34<<16|2), preservando o payload opaco. Reusar SimpleMath PRE/POST; rel?gio compartilhado por identidade controlador/mundo/pawn autoriza apenas um incremento a cada 0.7 s de WorldInfo.TimeSeconds. Uma tentativa duplicada retorna Block e encerra a cadeia redundante. Reset remove endere?o e rel?gio; mudan?a de mundo ou recuo do rel?gio permite recupera??o. N?o h? nova consulta peri?dica, snapshot de skills ou varredura de atores. Contextos inv?lidos produzem aviso deduplicado sem exce??o escapar do callback.

49 testes relevantes aprovados (Anarchy, Outburst, disparos de Outburst, Typecast e foundation). Cobertura adicional: ranks 5/10/11 no mesmo instante, meio intervalo bloqueado, incremento ap?s 0.7 s, mundo/tempo/reset. Sintaxe Python e TOML v?lidos. Confirmar no jogo ap?s reiniciar: equipar/desequipar COM de Outburst; cada incremento deve continuar unit?rio e separado por 0.7 s. Cap continua 3 por rank, dano 2x e custo por disparo preservados. N?o foram gerados/instalados pacotes.


## 2026-11-16 ? Gaige 0.1.45: combate nativo de Anarchy e cap de Outburst

Outburst retorna a 5 ac?mulos por rank efetivo (25 em 5/5). Mantidos gera??o compartilhada de um ac?mulo/0.7 s, dano individual 2x e consumo m?ximo de um ac?mulo por disparo.

A tentativa antiga de Anarchy usava Controller.IsInCombat(False); o autor confirmou que ela impedia perda dentro e fora de combate. Essa consulta n?o ? reutilizada. Pesquisa nos dados nativos: os eventos DamagedEnemy/DamagedByEnemy entram no node 38 (SimpleMath_471), que soma 1 a VariableData[29]; Delay_488 (5 s) leva ao node 60 (SimpleMath_477), que subtrai 1 desse mesmo contador. O node 16 (CompareFloat_477) consulta a mesma vari?vel no caminho de ganho por reload. Isso identifica a atividade de combate pr?pria de Anarchy, n?o proximidade de inimigos ou m?sica de combate.

Implementa??o: no SimpleMath j? existente, capturar B resolvido + incremento/decremento para os dois writers de combate, em contexto local validado, e registrar no POST a contagem por identidade controlador/mundo/pawn. Novo PRE escopado ao CompareFloat_481 observa a entrada OnWeaponManuallyReloaded sem bloquear seus outputs; l? GetSkillGrade da defini??o nativa de Discord somente nessa recarga e fixa a decis?o. Apenas o writer de perda SimpleMath_475 ? bloqueado quando a recarga come?ou fora do combate nativo e Discord est? indispon?vel. Uma perda iniciada em combate continua at? concluir mesmo se o contador expirar. Discord mant?m suas ativa??es/desativa??es e seu dreno _479; FFYL n?o recebe prote??o. Reset limpa estados, endere?os e refer?ncias. Contexto remoto n?o apaga uma decis?o local. Falhas na consulta local/rank deixam a perda nativa passar, com erro deduplicado. Nenhum polling, busca global, congelamento do atributo de stacks ou snapshot adicional.

59 testes focados/adjacentes passaram: Anarchy, Outburst, disparos, Typecast, Discord e foundation. Cobrem a matriz dentro/fora com/sem Discord, janelas de combate sobrepostas, mudan?a imediata de rank de Discord, expira??o de combate durante a cadeia de perda, reset, contexto inv?lido e FFYL. Python AST e TOML v?lidos. Os testes simulam callbacks e n?o comprovam a ordem/contexto real no jogo.

Pendente: reiniciar com a vers?o nova; sem Discord, testar recarga parcial fora de combate (preserva) e logo ap?s causar/receber dano (perde). Ap?s ao menos cinco segundos sem dano, repetir fora de combate. Com Discord dispon?vel, testar ativa??o e desativa??o por recarga parcial nas duas situa??es. Sem pacote gerado ou instalado.


## 2026-11-16 ? Gaige 0.1.46: investiga??o de stutter raro

Autor relata pausas infrequentes de 2?3 s. SDK log atual confirmou Gaige 0.1.45, sem exce??es/flood de erro e sem amostras PonyTransfer nessa sess?o. O probe peri?dico foi ampliado para rotinas internas de Gaige, mantendo medi??o de Endgame. Autor executou a captura e informou que a pausa n?o ocorreu. Na ?ltima rodada de 35 s (02:05:24?02:05:59 UTC), m?ximos observados: Gaige _sync_burn_hud 2.307 ms, _refresh_skill_effects 2.140 ms; Endgame _apply_rules 6.442 ms e _check_target 6.276 ms. Os totais s?o inclusivos: n?o somar tempos de fun??o pai e filha como trabalho separado. As 8384 chamadas de _check_target incluem retornos pela distribui??o em slices; n?o s?o 8384 leituras/escritas nativas. N?o h? evid?ncia de que essas rotinas tenham provocado a pausa de segundos, nem motivo demonstrado para alterar o scheduler do Endgame.

Redund?ncias confirmadas corrigidas em Gaige: Electrical Burn percorria ActiveStatusEffects antes/depois de cada tentativa, inclusive quando outra aplica??o confirmada j? tinha renovado o buff no mesmo quadro. Agora a checagem ? omitida somente se o buff ativo (ou ativa??o j? enfileirada/pendente) j? cobre now+10 s na mesma identidade; falhas, quadro seguinte, rank divergente ou helper ausente continuam verific?veis. More Pep ainda ajusta dura??o de shock independentemente disso. No teste com 41 aplica??es no mesmo quadro, snapshots ca?ram de 82 para 2 sem mudar o prazo; no pr?ximo quadro nova confirma??o continua obrigat?ria. Status hook retorna cedo sem fontes ativas. Router SimpleMath reutiliza um ?nico endere?o nativo por chamada, preservando o retorno inativo sem leitura do objeto.

Diagn?stico continuado: [GaigeRebalance][SlowMaintenance] registra somente manuten??o >=100 ms, no m?ximo uma vez a cada 30 s, com tempo total e checkpoints de configura??o, Deathtrap, marcas, mods de classe e os dois HUDs. N?o escreve valores de gameplay e n?o mede congelamentos que ocorram fora dessas rotinas. Mantido o diagn?stico de Potent as a Pony conforme autoriza??o anterior.

99 testes focados/adjacentes aprovados: Electrical Burn, More Pep, HUDs de Burn/Sterner, Typecast, Anarchy, Outburst/disparos e foundation. Cobrem coalescimento apenas ap?s confirma??o, rechecagem no quadro seguinte, preserva??o de More Pep, callbacks inativos, uma leitura de endere?o e limita??o dos avisos de tempo. Python AST/TOML e script do probe v?lidos. Atualizar/reiniciar e continuar gameplay; se a pausa voltar, conferir SlowMaintenance e capturar uma ocorr?ncia real antes de atribuir causa. N?o afirmar resolu??o definitiva: o engasgo relatado n?o ocorreu durante a medi??o. Nenhum pacote gerado/instalado, nenhum c?digo de Endgame alterado.


## 2026-11-16 ? Gaige 0.1.47: Make It Sparkle depende de eletrocuss?o

Removidos a vulnerabilidade pr?pria de 40% por 8 s aplicada por Deathtrap, marcas/frames, captura de dano e ramo no multiplicador gen?rico de Gorillas. Preservada a infus?o elemental nativa de Deathtrap. Nova parte: +50% de dano de arma convencional (D_Attributes.Weapon.WeaponDamage, MT_Scale) somente para Gaige, sem acumular por inimigo, enquanto um inimigo vivo e hostil estiver eletrocutado. A autoria da eletrocuss?o n?o ? restrita a Gaige.

Implementa??o: reutilizar o POST de ApplyStatusEffect j? existente, inclusive quando More Pep/Electrical Burn est?o inativos. Registrar alvos/componentes observados com refer?ncias fracas, limite 128 e identidade do mundo/personagem. Confirmar efeitos reais em ActiveStatusEffects; tentativas falhas n?o ativam. O sincronizador retorna sem leituras nativas quando ocioso e limita verifica??es a 0.25 s (ou ao prazo do status, se menor), encerrando a busca assim que h? um testemunho v?lido; listas de outros inimigos n?o s?o lidas enquanto ele basta. Ao morrer, perder hostilidade ou ficar sem shock, o alvo ? removido e outro observado pode sustentar o b?nus. Remo??es antecipadas/morte s?o reconhecidas em at? um ciclo; a dura??o nativa do helper limita a expira??o normal ao prazo do efeito. Status j? existentes antes da observa??o/aloca??o precisam de nova aplica??o para entrar no registro; n?o h? varredura global de recupera??o.

Helper Skill nativo tempor?rio, sem grafo/eventos/HUD, aplica o b?nus ?s armas por TARGET_Self, grade fixa 1 e dura??o ligada ao efeito confirmado. Ativa/desativa apenas nas transi??es; refer?ncia da inst?ncia evita varrer ActiveSkills a cada confer?ncia est?vel. Rank zero e reset/travel/disable limpam b?nus e registros. Preview inferior exibe Gun Damage +50%; texto superior preserva a infus?o e explica a condi??o sem percentual duplicado. Helper e preview antigos de vulnerabilidade s?o removidos das liga??es do mod. Probe peri?dico agora pode medir _sync_sparkle_buff.

120 testes offline focados/adjacentes passaram (91 de Sparkle/Gorillas/Electrical Burn/More Pep/Deathtrap scaling/foundation/Burn HUD/Deathtrap attacks e 29 de Evil Enchantress/Pony/diagn?stico Pony). Cobertura espec?fica: efeito original preservado, uma ativa??o em v?rias aplica??es, m?ltiplos alvos sem acumular, morte, cura do status, expira??o, reaplica??o, remo??o de pontos, aliados/jogador exclu?dos, reset, caminho ocioso, limite 128, sem leituras de outras listas quando h? testemunho e sem nova varredura do gerenciador em estado est?vel. Sintaxe Python/TOML v?lidos. Nenhum pacote gerado/instalado.

Pendente no jogo: reiniciar, alocar Make It Sparkle e aplicar eletrocuss?o em inimigo vivo; comparar dano de arma com/sem status e verificar retorno ao normal quando acabar ou o alvo morrer. Repetir com dois inimigos e troca de arma; n?o deve acumular 50% adicionais. A infus?o original de Deathtrap deve continuar funcionando. Resultado offline n?o comprova aplica??o nativa real.


## 2026-11-16 ? Gaige 0.1.48: HUD de Make It Sparkle

Adicionado indicador com SkillIcon nativo de Make It Sparkle enquanto o b?nus condicional de arma est? ativo. `_sync_burn_hud` e `_hide_burn_hud` agora aceitam `sparkle=True`, reutilizando a aloca??o que reserva slots de skills compradas/ativas, filhos rastreados, ?cones nativos e remapeamentos. Helper visual GR_ShockGunHUD n?o possui efeitos, grafo ou eventos; o helper de dano permanece independente. Falta de espa?o n?o desliga/reaplica o b?nus. Recupera??o usa manuten??o existente; prepara??o inicial aproveita a sincroniza??o de 0.25 s at? o indicador ser ativado, sem novo hook ou busca global. Dura??o/StartTime acompanham o prazo confirmado do buff. Cleanup oculta primeiro o visual e revalida o controlador antes de desativar o gameplay; reset remove a flag mesmo em teardown.

43 testes focados/adjacentes passaram (Sparkle HUD, Sparkle, Burn HUD, Sterner HUD e foundation). Cobertura nova: s?mbolo original, visual sem efeitos, uma ?nica inst?ncia, reserva/remapeamento de outros slots, HUD cheio e recupera??o, fim do status, reset e aus?ncia de consultas de HUD quando inativo. Sintaxe Python e TOML v?lidos. Nenhum pacote gerado/instalado. Pendente no jogo ap?s reiniciar: com Make It Sparkle alocada, eletrocutar inimigo e confirmar o s?mbolo durante o b?nus; verificar desaparecimento quando o ?ltimo alvo morrer/perder o efeito e coexist?ncia com Electrical Burn/Made of Sterner Stuff.


## 2026-11-16 ? Gaige 0.1.49: n?meros e Five Gorillas para Deathtrap

Potent as a Pony: vida m?xima de Deathtrap de 10% para 20% por rank; transfer?ncia preservada em 5%. Upshot Robot: dano de arma de Gaige de 10% para 15% por ac?mulo e melee de Gaige/Deathtrap para 15%; valores dos previews tamb?m atualizados, sem alterar gatilhos, dura??o nativa ou contador. Wires Don't Talk: apenas o atributo InstigatedShockStatusDamageModifier passa a 20% por rank; impacto de shock mant?m 6%. Five Gorillas: preview e b?nus de Gaige passam a 5% por rank; texto inclui Deathtrap. No ramo de dano do pet j? existente, a composi??o ? (1 + b?nus de progress?o do pet) * (1 + 0.05 * rank efetivo de Gorillas), aplicada uma vez no escopo e restaurada ao sair. A raz?o dos initializers de Clap/Stare/One Two Boom permanece intacta para preservar sua curva pr?pria sem duplicar Gorillas. Sem novos hooks, scans ou consultas peri?dicas.

56 testes relevantes/adjacentes passaram: Wires, Upshot, Gorillas, Pony e logs de transfer?ncia, escalamento de Deathtrap e ataques especiais. Incluem ranks extras, coeficientes separados de impacto/DoT, previews, idempot?ncia, nested hits, imunidades e dano de pet em seis categorias com Gorillas nos ranks 1, 5 e 11. Python AST e TOML v?lidos. N?o houve teste no jogo nem pacote gerado/instalado; confirmar os valores ap?s reiniciar.


## 2026-11-16 ? Gaige 0.1.50: Outburst 2.5x e cooldown 36 s

Outburst passa de `2 / estoque` para `2.5 / estoque` no escopo tempor?rio de dano. Mantidos gera??o 0.7 s, cap 5 por rank, chance por rank e um ac?mulo por disparo. Deathtrap: dados nativos confirmam `GD_Tulip_Mechromancer_Skills.Action.Cooldown_DeathTrap` como InventoryAttributeDefinition com ConstantAttributeValueResolver_0 de valor 60. Configura??o existente de Deathtrap agora exige esse resolver e escreve 36 de forma absoluta/idempotente, antes da inicializa??o normal dos recursos; n?o altera o cooldown vivo em andamento nem remove os b?nus de cooldown rate. Sem novos hooks ou consultas peri?dicas. Descri??es de dano/cooldown e metadados atualizados; multiplicador continua oculto na descri??o inferior de Outburst conforme pedido anterior.

33 testes focados/adjacentes passaram: Outburst, identidade por disparo, escalamento de Deathtrap e 20% Cooler. Teste adicional verifica valor nativo 60->36 e repeti??o sem acumular altera??es. Python AST/TOML v?lidos. Pendente no jogo ap?s atualizar/reiniciar: confirmar dano de Outburst e cooldown base de Deathtrap sem b?nus, depois com 20% Cooler. Nenhum pacote gerado/instalado.


## 2026-11-16 ? Gaige 0.1.51: Unstoppable Force

Troca da linha nativa FootSpeed por D_Attributes.Weapon.WeaponReloadSpeed, com Base/PerGrade -.11 (intervalo de recarga) e SignStyle OppositeSign para exibir +11% de Reload Speed por rank. Removida refer?ncia a movimento no texto. Regenera??o nativa preserva Init_UnstoppableForce_ShieldRegeneration_Calc e seu preview; ConstantAttributeValueResolver_0 de Att_UnstoppableForce_ShieldRegen_PerLvl passa de .008 para .01, ou 1% do escudo m?ximo/s por rank. N?o substitui a f?rmula baseada no escudo m?ximo nem altera SkillType, constraints, gatilho ou dura??o da kill skill. Nova configura??o pendente liga-se ao prepare/maintenance/reset existentes, com escrita idempotente e suporte a COM pela rotina de Grade j? usada; nenhum novo hook.

19 testes focados/adjacentes passaram (Unstoppable Force e foundation), incluindo ranks 1/5/11, remo??o do COM 10->5, preserva??o do initializer/preview, sinal da recarga, dura??o/gatilhos, idempot?ncia e depend?ncia ausente/layout inesperado sem aplica??o parcial. AST Python e TOML v?lidos. Pendente no jogo ap?s reiniciar: eliminar inimigo, confirmar +55% de recarga e 5% de escudo m?ximo/s em 5/5 durante a janela nativa, sem aumento de movimento. Nenhum pacote gerado/instalado.


## 2026-11-17 ? Gaige 0.1.52: Wires preview e Electrical Burn com cad?ncia

Wires tinha somente a apresenta??o nativa Shock/Electrocute Damage ligada ao atributo de impacto, portanto mostrava 6% como se valesse para ambos. Agora a apresenta??o original se chama Shock Damage e a segunda apresenta??o GR_ElectrocuteDamage usa InstigatedShockStatusDamageModifier, mostrando 20%/rank separadamente. Mantidos os valores de gameplay e a leitura nativa de rank/COM.

Electrical Burn: Att_ElectricalBurn_ProcChance:ConstantAttributeValueResolver_0 sobe de .04 para .08; Base/PerGrade da linha nativa de preview acompanham .08, mantendo seu BaseValueAttribute, DamageEvents, feedback e grafo de proc. O b?nus adicional usa apenas STATUS_EFFECT_Ignite confirmado de autoria Gaige, e n?o Shock. Helper GR_FireRateBuff cont?m uma ?nica linha WeaponFireInterval, MT_Scale, -.06 por rank; apresenta??o GR_BurnFireRate usa OppositeSign para mostrar +6% de Fire Rate. Removidos os efeitos de cr?tico de arma/melee, resolver privado antigo e preview de cr?tico. Discord mant?m seu pr?prio atributo de cr?tico com o mesmo caminho nativo e valores anteriores. HUD GR_FireRateHUD reutiliza s?mbolo, dura??o e aloca??o existentes, sem hooks adicionais. Mantidos 10 s, renova??o sem acumular, suporte a COM, confirma??o de aplica??o real, coalescimento no mesmo quadro, limpeza de viagem/reset/disable e prote??o de reentrada.

67 testes focados/adjacentes passaram: Wires, Electrical Burn, Burn HUD, More Pep, Sterner HUD, Sparkle HUD e foundation. Cobrem o novo gatilho Burn (Shock isolado n?o ativa), chance nativa, sinal negativo do intervalo/preview positivo, remo??o de cr?tico, preserva??o do grafo/feedback nativo, atualiza??o de rank/COM, aplica??es resistidas, renova??o, fila, teardown e independ?ncia da dura??o de shock de More Pep. AST Python/TOML v?lidos. Pendente no jogo ap?s reiniciar: Wires 5/5 deve mostrar +30% Shock e +100% Electrocute em linhas distintas; Electrical Burn 5/5 mostra 40% de chance e +30% Fire Rate por 10 s ap?s aplicar Burn, com HUD. Nenhum pacote gerado ou instalado.


## 2026-11-17 ? Gaige 0.1.53: Mind Shock substitui Shock Storm

Efeito anterior descartado: KillEvents e BehaviorProviderDefinition do skill nativo s?o desativados; saem STORM_DAMAGE/_storm_address, o ajuste de raio e o ramo de dano da nova no escopo CauseDamage. O identificador nativo ShockStorm permanece para ?rvore/COM; nome exibido Mind Shock. Cr?tico confirmado com dano positivo a inimigo hostil concede um stack (m?ximo 5), renova a janela conjunta de 10 s. Cada stack concede .016 por rank efetivo de Critical Hit Damage de arma e melee; rank 5 * 5 stacks = .40. Atributo melee nativo ? usado quando dispon?vel; sen?o, clone privado do resolver de cr?tico de arma aponta para CurrentMeleeCriticalHitBonus sem alterar o atributo global.

Sem hooks novos: PRE TakeDamage cria frame leve s? com a skill ativa; POST AdjustDamage confere bWasCrit, autoria, alvo, dano positivo e tipo n?o curativo; POST TakeDamage, ap?s o escopo de dano, concede o buff. Isso evita chamar o gerenciador de skills dentro do c?lculo de dano. Helper tempor?rio usa grade=rank*stacks, sem grafo/eventos/HUD pr?prios. Refer?ncia fraca da inst?ncia evita scan a cada cr?tico; acima do cap n?o atualiza a grade. Estado pendente impede ativa??es duplicadas, gerenciador ocupado enfileira, manuten??o usa snapshot existente para COM/expira??o. Revalidar estado/contexto ap?s ActivateSkill e obter snapshot novo antes de guardar a refer?ncia; reset durante callback n?o pode restaurar estado antigo. Na publica??o atrasada, Duration=10 e StartTime=expires-10 preservam o prazo original. Sem resetar StartTime/Duration a cada manuten??o est?vel.

HUD: extens?o mind=True dos helpers visuais compartilhados; GR_MindHUD usa a arte original, grade visual 1..5 e CustomStackCount baseado na Grade. Mant?m reserva de slots/remapeamentos e b?nus independente do espa?o. Cleanup remove visual e gameplay com revalida??o ap?s callbacks. Buff e contador expiram juntos; respec/travel/reset limpam o estado.

90 testes focados/adjacentes passaram (Mind Shock, Evil Enchantress, Gorillas, Cherry, DFA, Outburst, Burn HUD, Sterner HUD, Sparkle HUD e foundation). Casos novos: cap, c?lculo 40%, ranks 1/5/11, renova??o, mudan?a de COM, expiry, gerenciador ocupado, cr?ticos positivos/zero/heal/estrangeiros/aliados, HUD cheio, contador/arte/slot, reset durante ativa??o e fallback melee. AST Python/TOML v?lidos. Pendente no jogo: cr?ticos com Mind Shock 5/5 devem subir o HUD at? 5 e sustentar +40%, renovar 10 s sem somar al?m do cap e expirar sem novos cr?ticos; conferir coexist?ncia com os outros ?cones e aus?ncia das antigas novas em kills. Nenhum pacote gerado/instalado.


## 2026-11-17 - Gaige 0.1.54: Explosive Clap rescue

Explosive Clap substitui o ataque e o bonus passivo de dano explosivo por resgate no FFYL com Deathtrap proprio vivo/ativo. SetupPlayerInjuredState POST apenas arma referencias fracas; a manutencao existente processa no proximo tick, fora dos escopos de dano. Confere novamente personagem, mundo, rank, FFYL e pet antes de EndActionSkill; depois revalida referencias e usa SetSecondWindReason(ESECONDWIND_AutoRevive) e RejuvenateFromInjured. Nao simula kill nem escreve vida/escudo diretamente. O cooldown normal da facanha depende do encerramento nativo, separado do ICD de 60 s do resgate.

SkillExpressionEvaluator:Evaluate PRE retorna falso somente quando Skill aponta para ExplosiveClap, impedindo os dois caminhos nativos da IA que concediam o golpe antigo. GetSkillGrade permanece intacto. Stare/One Two Boom preservam seu initializer, roid e curva; Clap sai dessa configuracao e do bonus elemental passivo.

ICD por controlador com WeakPointer, limitado a quatro entradas, usa monotonic e sobrevive aos resets internos/trocas de mapa do mesmo controlador; conta tempo de pausa, nao persiste ao fechar o jogo/recriar controlador. Reserva ocorre antes de callbacks para evitar reentrada. Tentativa expira em 2 s; falha nativa gera log uma vez por tipo, sem retries continuos. Caminho ocioso retorna antes de consultas ao jogador/skills e nao faz varreduras globais.

31 testes focados/adjacentes passaram (resgate, ataques restantes de Deathtrap e foundation); cobrem ICD, rank zero, pet morto, viagem, recuperacao natural, reentrada, encerramento bloqueado, escopo de dano e idle. Sintaxe Python e TOML verificadas. Pendente no jogo: com Clap alocada e Deathtrap ativo, entrar em FFYL deve encerrar o pet, iniciar cooldown e reviver uma vez; outra queda antes de 60 s nao deve resgatar; repetir apos 60 s com novo Deathtrap. Conferir ausencia do antigo Clap e do +20% explosivo. Sem pacote gerado/instalado; cooperativo ainda nao validado.


## 2026-11-17 - Gaige 0.1.55: Helping Hand e encerramento da barra

Relato: nome antigo, cooldown ausente no bloco inferior e barra de Deathtrap persistindo apos despawn. O dump nativo de ExplosiveClap mostra bDontDisplayNumber=True e um canal de preview WeaponPerShotAccuracyImpulse com TARGET_None. A configuracao anterior desvinculou o atributo e nao liberou numeros. Agora SkillName=Helping Hand; efeito e apresentacao compartilham o atributo nativo de preview, permanecendo sem alvo, Base=60/PerGrade=0; bDontDisplayNumber=False, remapeamento desligado, numero customizado e cores herdadas desativadas. Nenhum modificador de accuracy aplicado ao personagem.

EndActionSkill encerrava o ator sem necessariamente retirar a instancia temporizada. O resgate agora identifica exclusivamente a Skill_DeathTrap ativa do controlador num unico snapshot local e chama manager.DeactivateSkill(controller, definition). Nao reutiliza snapshot apos callbacks: revalida WeakPointer, mundo, pawn, estado da instancia e IsActionSkillRunning antes do revive. Gerenciador ocupado aguarda dentro da janela existente de 2 s; ausencia/ambiguidade da raiz cancela sem consumir pet/ICD. Sem varredura global, sem chamada dupla de encerramento, sem esconder a barra manualmente. O log anterior .54 registra Native recovery did not leave FFYL em uma tentativa; isso nao confirma se houve atraso de transicao ou falha real, e o resultado continua pendente no jogo.

28 testes focados passaram (Helping Hand e foundation), incluindo nome, atributo/canal sem alvo, numero habilitado, remocao da instancia temporizada antes de reviver, gestor ocupado, raiz ausente/estrangeira/duplicada, ator encerrado com skill ainda ativa, reentrada e ICD. AST e TOML validos. Teste pendente apos atualizar/reiniciar: conferir nome e Rescue Cooldown: 60 seconds, entrar em FFYL com Deathtrap, observar revive/barra removida/cooldown e repetir antes/depois dos 60 s. Nenhum sdkmod gerado ou instalado.


## 2026-11-17 - Gaige 0.1.56: HUD do cooldown de Helping Hand

Adicionado GR_RescueCooldownHUD, clone visual da propria skill, sem efeitos, eventos, grafo, contador ou arquetipo de facanha. O ramo cooldown=True dos helpers de HUD reutiliza _burn_hud_slot: reserva slots nativos, skills compradas/filhos, remapeamentos e icones em cache. HUD cheio so adia o indicador, sem alterar o ICD/resgate. Nao altera a skill original para torna-la rastreada.

_sync_clap_hud roda na manutencao existente de 1 s; sem cooldown e sem visual ativo retorna antes de ler HUD/manager. Tempo restante = deadline monotonic menos agora; converte para o relogio do mundo apenas na instancia visual. Assim trocar de mapa ou pausar nao reinicia o ICD real. _reset remove somente o visual atraves do dono fraco, preservando o deadline; apos reconfigurar, o HUD reaparece com o tempo restante. Expiracao remove o helper e a entrada vencida, preservando outras instancias. Sem hooks novos, scans globais ou procura do pet para desenhar o indicador. O indicador pode aparecer/desaparecer na proxima manutencao (ate cerca de 1 s).

60 testes focados/adjacentes passaram (Clap HUD/resgate, Burn HUD, Sterner HUD, Sparkle HUD, Mind Shock e foundation). Casos novos: arte propria, ausencia de efeitos, timer de 60 s, reserva de slots, HUD cheio/recuperacao, expiracao seletiva, reset/troca de relogio, pausa, instancia unica e fast return ocioso. AST/TOML verificados. Validacao no jogo pendente: ativar o resgate, conferir o simbolo durante o cooldown e sua remocao aos 60 s, coexistencia com os demais icones e continuidade apos viagem. Nenhum sdkmod gerado/instalado.


## 2026-11-17 - Gaige 0.1.57: Helping Hand bloqueada por propriedade de Actor

Log .56 de 12:16:37 UTC confirmou AttributeError: 'Skill' object has no attribute 'bDeleteMe'. A busca da Skill_DeathTrap e a revalidacao apos DeactivateSkill liam a propriedade de Actor em USkill (UObject), impedindo o resgate. Removidas somente essas duas leituras; permanecem validacao de instigador/Definition/SkillState e WeakPointer, alem de bDeleteMe nos atores reais. Fixtures da raiz e da skill estrangeira agora omitem bDeleteMe; o caminho de sucesso exige log sem erros. 20 testes focados de resgate e cooldown HUD passaram; AST valido. Nao houve mudanca de balanceamento, hooks ou frequencia de consultas. Pendente apos reiniciar com .57: entrar em FFYL com Helping Hand e Deathtrap ativo, confirmar revive, sumico da barra e inicio do indicador de cooldown. Nenhum sdkmod gerado/instalado.


## 2026-11-17 - Gaige 0.1.58: congelamento no FFYL com Deathtrap

Relato ao entrar em FFYL: imagem congelada com audio ainda ativo. O log .57 termina durante combate, sem traceback nem conclusao de Helping Hand; nao identifica a chamada exata bloqueada. Hipotese: encerramento sincrono da facanha no caminho do resgate/callback nativo. Removida a chamada direta manager.DeactivateSkill da raiz Deathtrap (e nao substituida por EndActionSkill).

Implementado estado em etapas: SetupPlayerInjuredState apenas arma; proximo PlayerTick valida dono/pet/rank/FFYL/raiz/Duration e reserva ICD. Escreve somente StartTime da instancia ativa para world_time-Duration-0.1, sem modificar Duration, definicao ou arquetipo global. Dump nativo confirma Skill_DeathTrap como DURATION_Timed. A fase expire aguarda SkillState nao ativo e IsActionSkillRunning falso (ate 5 s). A fase revive ocorre em outro tick, solicita AutoRevive/Rejuvenate uma unica vez e passa a confirm por ate 2 s. Saida assincrona de FFYL nao e tratada como falha imediata. Gerenciador ocupado/escopos de dano adiam; morte/viagem/reset cancelam. Sem loops de espera, retries de revive ou repeticao da escrita de StartTime.

Logs por tentativa: requesting native duration expiry, native Deathtrap duration ended, requesting native recovery e native recovery confirmed; timeout informa a fase. Sao diagnosticos temporarios para localizar o bloqueio, nao prova da sua origem. Mantido ICD de 60 s e HUD. Testes pro?bem explicitamente DeactivateSkill/EndActionSkill no resgate e simulam o tick nativo de expiracao separadamente. 38 testes focados passaram (resgate, cooldown HUD e foundation), incluindo encerramento travado com timeout, confirmacao assincrona, reentrada e reset durante callback. AST/TOML validos. Congelamento nativo nao e reproduzido por mocks; pendente reiniciar com .58 e testar FFYL com Deathtrap/Helping Hand, barra/cooldown e HUD. Nenhum sdkmod gerado/instalado.


## 2026-11-17 - Gaige 0.1.59: auditoria de estabilidade e chamadas repetidas

Escopo: callbacks de dano/status, escopos de modificadores temporarios, tracking de tiros/projeteis, manutencao/COM, auxiliares de HUD e resgate FFYL. Nenhum find_all/load_package, loop while ou exec/eval no modulo. Tracking de projeteis permanece limitado a 512, armas a 16, testemunhas de electrocute a 128 e cooldowns do resgate a quatro; estados associados usam WeakPointer/contexto de mundo. Mantidas assinaturas para nao reconstruir efeitos estaveis, retornos ociosos, snapshot fresco apos callbacks e prazos das fases do resgate. Esses limites nao comprovam ausencia de falhas nativas.

Correcoes: (1) Make It Sparkle registra pending_until real de 2 s antes de ActivateSkill; se a instancia ainda nao foi publicada, um novo tick reconcilia o snapshot sem repetir ativacao dentro da janela. Evita ate oito pedidos duplicados nesse intervalo. (2) Retirada a tentativa de recuperar o HUD do caminho estavel de status a cada 0.25 s; a manutencao visual de 1 s ja faz isso. Mantida verificacao de electrocute a 0.25 s e tentativa visual unica de recuperacao ao vincular uma instancia. (3) rejeicao de ActivateSkill so limpa _mind_state/_sparkle_buff se ainda for a propria reserva; callbacks que resetam/criam novo estado nao o perdem. Nenhuma mudanca de balanceamento/gatilho ou hook novo.

69 testes focados/adjacentes passaram: Sparkle, Sparkle HUD, Mind Shock, Helping Hand resgate/cooldown HUD e foundation. Novos testes conferem publicacao atrasada com uma unica ativacao, ausencia de chamadas HUD no caminho estavel de 0.25 s e preservacao de novos estados em callbacks rejeitados. AST/TOML validos. Nao executada suite completa de skills nao afetadas. Diagnostico PonyTransfer permanece limitado a uma amostra por segundo conforme autorizacao anterior, sem remocao nesta auditoria. Nao medida melhora de FPS; testes offline validam chamadas/fluxos, nao o custo do motor em gameplay.

Evidencia ao vivo adicional: log .58 em 2026-11-17 12:45:56.525Z pediu expiracao nativa; .541Z confirmou fim de Deathtrap; .559Z pediu recuperacao; .575Z registrou native recovery confirmed. Essa tentativa concluiu sem erro, diferentemente do congelamento relatado na .57. Nao generalizar para todas as situacoes/coop; testes extensivos do usuario continuam. Nenhum sdkmod gerado/instalado.


## 2026-11-17 - Gaige 0.1.60: Typecast e publicacao nativa de Anarchy

Relato: segundo/terceiro stacks ausentes apesar de rank 5. Primeira captura confirmou SimpleMath_471/477 como contador float de combate, com Anarchy inalterada. Segunda captura confirmou ContextObject/SelfObject como Skill de Anarchy, SkillInstigator correto e publicacao Result por PublishBehaviorOutput; os eventos repetitivos 461/473 consumiram o limite sem registrar um ganho ordinario. Assim, as capturas nao comprovam ainda o timing de gravacao dos writers de stacks. O dump do grafo distingue Result/B como variavel de atributo em 465/467/474 e float em 471; header SDK confirma PublishBehaviorOutput(float Result, KernelInfo). A captura foi limitada tambem por caminho/etapa para nao perder eventos relevantes novamente.

Corrigida whitelist para 465/467/474, limpando entradas anteriores ao reconfigurar. PRE Apply registra dono/contexto/contador anterior/rank/endereco; PRE PublishBehaviorOutput, somente dentro desse frame, valida delta ordinario +1 e ajusta Result em vez de chamar SetAttributeBaseValue depois da operacao. Resultado inclui +1 garantido e mais +1 com chance min(100%,10%*rank), limitado ao cap. Encaminha Result e KernelInfo para funcao nativa com prevent_hooking_direct_calls e retorna Block, evitando replay. Marcacao published e _typecast_adding protegem recursao/duplicacao; perdas, bulk grants, counters, estrangeiros e callbacks apos reset passam sem amplificacao. POST Apply permanece apenas para desempilhar frame e manter estado de combate compartilhado. Sem scans por acerto, sem polling de Anarchy ou escrita de payload opaco do grafo. Log unico Typecast Iconoclast native output mostra rank/ordinary/with_bonus.

Esta implementacao substitui a abordagem antiga documentada de confirmar delta no POST e escrever diretamente o DesignerAttribute; nao tratar aquelas notas como descricao atual. 59 testes focados/adjacentes passaram (Typecast, Anarchy, Outburst, tracking de disparos e foundation). Mais 12 testes Typecast repetidos apos limpeza idempotente da whitelist. Novas fixtures simulam publicacao nativa com contexto Skill real; testam cap, ranks/COM, chance, ganhos sem efeito, recursao, combate separado, publicacao unica e falha sem replay. AST/TOML verificados. Pendente apos atualizar/reiniciar .60: com espaco abaixo do cap, cada ganho ordinario deve fornecer dois stacks, ou tres conforme chance (50% em 5/5,100% em 10/5); confirmar log unico sem erros. Nenhum sdkmod gerado/instalado.


## 2026-11-17 - Gaige 0.1.61: Discord 1.8 s e 20% Cooler por critico

Discord: Delay=1.8 no mesmo no nativo e validacao de persistencia, sem alterar payload opaco, condicoes, bonus ou toggle por reload. Testes de preservacao de grafo/arvore ajustados.

20% Cooler remove o cooldown rate passivo: unica linha do atributo nativo passa a TARGET_None, preview .48 por rank. Descricao explica reducao por critico, bloco inferior mostra segundos, FloatPrecision=2 e RoundingMode Float para evitar arredondar .48 a zero. A manutencao COM existente cacheia WeakPointer da skill e o id; nao soma pontos de COM duas vezes. O caminho compartilhado de criticos de Mind Shock passa a aceitar Cooler sozinho, identifica bWasCrit com dano positivo/nao curativo contra inimigo e confirma uma vez ao fim de TakeDamage. Sem novos hooks, timer, polling ou ICD adicionado.

Pool: somente IsActionSkillCoolingDown verdadeiro, CurrentValue e ConsumptionRate positivos/finitos. Reduz .48*min(rank capturado,rank atual)*ConsumptionRate e limita CurrentValue a zero. Usa SetCurrentValue nativo; nao reconstroi pool, nao altera o cooldown base nem ajuda durante Deathtrap ativo. Guard _cooler_writing bloqueia reentrada de callbacks. Revalida contexto depois da escrita antes de continuar Mind Shock. Cr?ticos em escudo contam; curas/dano zero/nao critico/estrangeiros nao contam. Limpeza ao reset e fontes fracas no snapshot existente.

61 testes focados/adjacentes aprovados: Cooler, Discord, Mind Shock, Evil Enchantress, Outburst e foundation (59 na rodada inicial; Cooler repetido com 11 testes apos adicionar duas integracoes). Cobertura: .48/2.4/5.28 s, consumo do pool variavel, criticos consecutivos sem ICD, clamp zero, publicacoes repetidas do mesmo dano, rank/COM, reentrada, ausencia de Mind Shock, coexistencia das duas skills e viagem em callback. AST/TOML validos. Pendente no jogo apos atualizar .61: cr?ticos com Deathtrap em cooldown devem adiantar 2.4 s em 5/5; Discord deve consumir um stack por 1.8 s. Nenhum sdkmod gerado ou instalado.


## 2026-11-17 - Gaige 0.1.62: Discord float32 bloqueava Helping Hand

Log .61: 16:09:19.417Z Could not configure skills: Discord decay interval did not persist; 16:09:20.053Z Class-mod maintenance com o mesmo erro. Nao havia etapas de resgate Helping Hand registradas. A sequencia de inicializacao e manutencao configura Discord antes de Helping Hand: a excecao interrompia esse caminho antes de configurar o resgate e antes do snapshot de ranks. Assim, ausencia do resgate nesta sessao nao apontava para falha nova nas fases FFYL.

Causa reproduzida offline: float32(1.8)=1.7999999523162842, que falhava no math.isclose padrao rel_tol=1e-9. Comparacao ajustada somente para Delay de Discord com rel_tol=1e-6/abs_tol=1e-6. Continua rejeitando escrita ignorada e binding incorreto e restaura valor/binding em falhas reais. Nao modifica o resgate, ICD ou balanceamento.

31 testes focados aprovados (Discord, Helping Hand resgate e cooldown HUD). Novos testes usam propriedade que converte cada escrita para float32, repeticao idempotente, prepare_skills chegando a _configure_clap_rescue e rollback quando a escrita nativa e rejeitada. AST/TOML validos. Pendente atualizar/reiniciar .62, confirmar ausencia do erro Discord e ativar Helping Hand com ponto alocado, Deathtrap vivo e ICD livre. Nenhum sdkmod gerado/instalado.


## 2026-11-17 - Gaige 0.1.63: Discord 2.5 s

Intervalo de perda de um stack de Discord alterado de 1.8 para 2.5 s, incluindo validacao e textos atuais. Preservados rel_tol/abs_tol=1e-6, binding nativo e rollback. Nenhuma alteracao no resgate/cooldown de Helping Hand. 31 testes focados/adjacentes aprovados (Discord, Helping Hand resgate e HUD), incluindo float32 e inicializacao chegando a Helping Hand. AST/TOML validos. Sem pacote gerado/instalado; confirmar intervalo no jogo apos atualizar.


## 2026-11-17 - GaigeRebalance 1.0.0: preparacao do lancamento

Versoes project/sdkmod, README e indice raiz alinhadas em 1.0.0; nome de pacote GaigeRebalance preservado. Descricao do Mod Manager sintetizada para apresentar o mod final, requisitos, compatibilidade, creditos e licenca, sem o texto longo acumulado de cada iteracao. README remove linguagem de scaffold/futuro, corrige tabela GFM interrompida por linhas vazias, descreve instalacao de uma unica copia e reinicio ao atualizar/desativar. Exemplo Pony em 5/5 corrigido de +50% para +100% de vida de Deathtrap, conforme .20/rank ja existente. Licenca de uso pessoal/permissao previa de Kgx37b9 mantida sem alteracoes.

Removidos PONY_DEBUG_LOGGING, estado/funcoes Pony debug e chamadas de coleta a cada hit, conforme retirada autorizada para o lancamento. Transferencia de dano permanece igual. Removidos logs informativos temporarios das etapas de Helping Hand, publicacao Typecast e primeira reducao de Cooler; permanecem erros e alerta SlowMaintenance limitado. Log de enable reduzido a versao. Nao removidas guardas, scopes, prazos, erros ou mecanicas. Scripts de diagnostico em Suporte ficam fora do pacote e nao executam automaticamente.

93 testes focados/adjacentes passaram: Pony/telemetria removida, Sterner/HUD, Typecast, Helping Hand resgate/HUD, Cooler e foundation. Novos checks de release confirmam ausencia dos helpers temporarios, split 75/25 preservado e ausencia de leituras diagnosticas de vida/escudo no TakeDamage ocioso. Nao executada suite completa do workspace. AST de codigo/testes e TOML verificados, versoes alinhadas. Evidencias de gameplay e limitacoes anteriores permanecem no historico; nao afirmar validacao universal ou coop. Nenhum sdkmod gerado, instalado ou publicado nesta etapa.


## 2026-11-17 - Gaige 1.0.1: Rational Anarchist com Typecast

Relato: Rational nao concede os 25 stacks iniciais. Log da sessao carregada (.63) mostra Typecast publicando ordinary=1, with_bonus=2. Dump do grafo Anarchy: ganho SimpleMath_467 segue para CompareFloat_476, com ramo de igualdade seguindo a Conditional_59/SkillExpressionEvaluator de RationalAnarchist e depois SimpleMath_466 (NoChange). Amplificar antes dessa verificacao interfere no primeiro ganho esperado. A skill nativa de Rational nao tinha sido editada diretamente.

Correcao localizada em publish_typecast_gain: apos validar ganho ordinario +1, se before=0 e GetSkillGrade(Rational)>0, libera a publicacao original sem rolar chance ou invocar func novamente; o grafo nativo continua responsavel pelos 25. Ganhos posteriores usam Typecast normalmente. Sem Rational, Typecast continua desde zero. Cache da definicao Rational em WeakPointer durante _configure_typecast, limpo em _reset; rank atual consultado somente quando sai de zero (inclui mudanca de pontos sem snapshot adicional). Ausencia da dependencia deixa a configuracao pendente, sem alteracao parcial. Nenhuma escrita manual de 25, alteracao da skill Rational, hook adicional ou polling.

63 testes focados/adjacentes aprovados: Typecast, Anarchy, Outburst/tracking e foundation. Novos casos simulam a checagem nativa apos a publicacao, 0->1->25, proximo ganho 25->28 com terceiro proc, Rational nao alocada, alteracao de rank ao zerar e dependencia ausente/reset. AST/TOML validos. Pendente atualizar/reiniciar 1.0.1, com Rational alocada e contador zerado, ganhar Anarchy por kill/recarga de pente vazio e conferir 25; depois conferir extras normais de Typecast. Nenhum sdkmod gerado/instalado.


## 2026-11-18 - Gaige 1.0.2: Wires retornava aos coeficientes nativos

Probe de 18:10:41Z na sessao 1.0.1: _wires_pending=False, dependencias presentes, duas apresentacoes separadas ja configuradas, mas BaseModifierValue e PerGradeUpgrade de ambos os efeitos eram .0299999993. Nao era apenas rotulo: a definicao realmente estava em 3%/rank. Native_grade=0 e nenhuma instancia ativa registrada, portanto a captura nao mede modificadores aplicados com pontos investidos nem identifica quem reverteu os valores apos configurar. Nao atribuir a um mod especifico sem nova evidencia.

Correcao: _wires_definition_ref e assinatura esperada guardam a definicao e os campos relevantes. _maintain_wires roda no passe existente de 1 s; estavel so compara dois efeitos e suas apresentacoes, sem find_object, construct, scan de ActiveSkills ou escrita. Se coeficientes/bindings/previews mudarem, _configure_wires restaura .06/.20 em Base/PerGrade, TARGET_Self/MT_Scale, inicio no rank1/intervalo1/bonuslist vazia; reconstrucao e invalidacao limitadas a Wires. Nao limpa todas as assinaturas das demais skills. Duas linhas explicitas Shock Damage/Electrocute Damage, percentuais positivos e referencias corretas aos atributos. Dependencia faltante retorna antes de aplicar linhas parciais. Nenhum hook ou consulta por hit adicionado.

23 testes focados/adjacentes passaram (Wires e foundation): reversao apos configurar, reparo da definicao e EffectData ativo, previews/bindings, preservacao de assinaturas alheias, ausencia de lookup/construcao quando estavel e escalamento de COM em ranks1/5/11. Em5/5 esperado .30 Shock e1.00 Electrocute; rank11 .66/2.20. AST/TOML e probe verificados. Pendente atualizar/reiniciar 1.0.2, alocar ponto em Wires e repetir probe_gaige_wires.py para medir Grade, Modifier.Value e EffectData reais; confirmar ausencia de regressao a3%. Nenhum sdkmod gerado/instalado.


## 2026-11-18 - Investigacao de hitch no lancamento de One Two Boom

Relato: pausa rara de 2-3 s ao Deathtrap usar One Two Boom; depois o usuario delimitou ao lancamento da esfera, mesmo sem atirar nela. Sessao carregada: Gaige1.0.1. Log sem excecao Gaige/SlowMaintenance no intervalo. Fonte atual1.0.2 nao instalada automaticamente. Revisao estatica: callbacks e initializer nao fazem busca global nem carregam pacote durante o dano; modificadores de Gorillas e classificacao de fontes tem cache. Nao alterado dano, area, roid, habilidade ou configuracao grafica com base apenas no relato.

Criado probe_gaige_boom_stutter.py: wrappers temporarios em funcoes internas, hooks de lancamento/explosao/inicializacao da esfera e PostRender para gaps; dados agregados/limitados e cleanup automatico ou mod._boom_stutter_probe_stop(). Primeira captura 18:28:35Z a18:31:27Z: frame gap3237.845ms em18:29:33.200Z, recent_boom=False e nenhuma chamada lenta na janela. Native orb_throw1 chamada max.475ms; inicializacao.100ms; explosao.318ms; projectileExplode.205ms. Python: HUD4.215ms max, allocator2.525ms, refreshSkillEffects2.268ms, setGorillaScope.461ms. As ~9912 chamadas de helper por frame somam37.514ms (Helping Hand) e20.539ms(Sparkle) em toda a captura; nao equivalem a uma pausa de segundos. Totais sao inclusivos e nao devem ser somados entre wrappers aninhados. Nao excluir todo o mod, outros mods ou o motor a partir desses trechos apenas.

Checks adicionais somente leitura: PhysXLevel=0 no ini; Launch.log PhysX GPU desativado/software e rendererPC-D3D-SM3; sem evento System/Display4101 na ultima hora. Amostra do processo: Private~1910.9MiB,WorkingSet~1675.6MiB,Virtual~2682.3MiB; nao prova saturacao ou GC. Launch.log estava sem flush recente de gameplay. Nenhuma evidencia suficiente para atribuir a GPU, PhysX, coleta de lixo ou streaming.

Captura ampliada para2min: timestamps dos eventos da esfera, ActivateSystem/SetTemplate de particulas, DynamicLoadObject e funcoes internas do Endgame ja carregado em sys.modules (sem importar/ativar outro mod). Eventos globais de particulas nao marcam recent_boom. Aguarda nova reproducao para distinguir recurso/efeito/outro callback; ainda sem causa confirmada. O script nao muda gameplay; wrappers/hooks restaurados no fim, reexecucao ou falha de instalacao.8 testes de instrumentacao passaram: retorno preservado, timeout2min, execucoes consecutivas sem nesting, erro parcial com cleanup, terceiro wrapper preservado, tempos/gap separados, particulas sem falsa correlacao e restauracao Endgame. Nenhum pacote gerado, modulo de gameplay alterado ou tweak grafico aplicado.


## 2026-11-18 - One Two Boom: Spiker Vladof identificada, pausa sem reproducao posterior

Nova observacao do usuario: stutters percebidos usando pistola E-tech Vladof junto da esfera; outras armas nao reproduziram. Captura ampliada de2min (18:37:13Z a18:39:13Z) sem frame gap>=250ms: orb_explosion12.889ms max; orb_throw.558ms; Endgame _apply_rules8.319ms; _check_target6.966ms; GaigeSparkle4.339ms. Nao houve evidencia de pausa de segundos nesses caminhos.

Captura controlada de60s (18:42:43Z a18:43:43Z), usuario atirou com a mesma arma antes/depois de invocar Deathtrap e confirmou ausencia de stutter nessa rodada. Dados reais: WeaponType_Vladof_Pistol, Barrel_Alien, elementoCorrosive, Projectile_Spiker. Native orb_throw.443ms, orb_initialization.094ms, orb_explosion10.725ms, weapon_fire35 chamadas max2.707ms, projectile_stats70 chamadas max.369ms, enemy_damage189 chamadas max8.036ms. Endgame apply_rules11.311ms max, check_target11.150ms; GaigeHUD3.246ms; normalizacaoEvilEnchantress.498ms; Outburst_generation1.638ms; Outburst_hit.154ms. Sem framegap>=250ms ou callback>=100ms. Totais inclusivos nao sao aditivos; profiler tem overhead temporario e nao mede todo renderer/GPU/motor.

Native dumpSpiker: grafo OnHitDamagableObject/OnHomingTargetChanged/OnSpawn/OnHitTheWorld/OnExplode com Attach/SetStickyGrenade/Detonate; nao presumir que seja Dart so por ser E-tech. As definicoes da esfera e da Spiker podem receber dano direto; isso sozinho nao comprova interacao defeituosa ou recursao. Nao foram encontrados ind?cios de explosao de chamadas nos trechos instrumentados, mas o hitch inicial3237.845ms nao foi reproduzido nas capturas posteriores. Nao atribuir definitivamente a One Two Boom, arma, shader, streaming, PhysX ou outro mod. Nenhuma correcao de gameplay/grafica aplicada sem evidencia; sem bump de versao.

Probe evoluiu para60s: snapshot de arma/projeteis, FireAmmunition, InitStats, TakeDamage, recursos/particulas, tracking Outburst e helpers de dano alem de rotinas Endgame ja carregadas. Auto cleanup/reexecucao/stop preservados;8 testes de instrumentacao continuam aprovados. Somente arquivos Suporte e notas tecnicas modificados nesta investigacao. Pendente apenas nova ocorrencia real para comparar os tempos; usuario pode reutilizar a captura se voltar, sem reinstalar o mod. Sessao observada1.0.1; fonte do projeto1.0.2 (reparo Wires) nao foi instalada por esta tarefa.


## 2026-11-18 - Captura continua ampla de combate/stutter

Pedido do usuario: medicao sem prazo para sessao longa. Criado Suporte/probe_long_stutter.py, separado da captura curta. Iniciar pelo console: py exec(open(r'C:/Users/Usuario/Documents/Mods/Mods Bl2/Projeto Vault Hunter Rebalance/Suporte/probe_long_stutter.py').read()). Parar manualmente: py __import__('GaigeRebalance')._long_stutter_probe_stop(). Checkpoint sem parar: py __import__('GaigeRebalance')._long_stutter_probe_report(). Sem auto-timeout; termina por stop ou saida do jogo. Reexecucao encerra a medicao anterior e a captura curta, sem aninhar wrappers. Recomendar stop antes de fechar para registrar resumo completo. Saida no unrealsdk.log.

Escopo: 20 pares de hooks nativos (disparo/Shared/Extra, reload, projeteis, dano AI/jogador/pipeline, status, FFYL, explosao/lancamento, particulas, DynamicLoadObject, audio). Hooks opcionais indisponiveis sao informados/removidos em pares sem abortar o restante; PostRender e necessario. Wrappers somente de funcoes Python ja carregadas, em modulos de personagens, Endgame e componentes BSABT/dialogue/veiculos quando presentes; nao importa nem ativa mods ausentes. Ate96 nomes por modulo/384 wrappers no total, priorizando helpers de runtime antes das configuracoes. Funcoes/decorators ja vinculados ao SDK nem sempre sao interceptados pela substituicao do nome no modulo; envelopes nativos e helpers cobrem parte desse custo, sem prometer cobertura integral.

PostRender registra distribuicao de intervalos e gaps>=100ms. Log detalhado no maximo uma vez a cada5s; conta tambem as ocorrencias suprimidas. Resumo por minuto com top12 picos e top6 totais da janela; stop imprime todos os agregados. Contexto e amostra de memoria/CPU a cada2s: mapa/arma/partes/COM quando disponivel, FFYL/HP/escudo, Deathtrap/cooldown. Memoria via GetProcessMemoryInfo do proprio processo, opcional; os.times para CPU acumulada. gc.callbacks mede somente GC do Python, nao GC do Unreal. Catalogo de ate128 pares arma/projetil do jogador, atualizado sem scan global. Classificacao de contexto tem idade explicita nos hitches, pois usa amostra anterior.

Memoria limitada:512 labels,32 chamadas lentas,32 eventos,120 intervalos recentes,128 pares de projeteis e64 niveis por hook. Nenhum find_all, sys.setprofile, dump de objetos, tracemalloc ou fila crescente. Sem repeticao de funcao nativa, mudanca de argumentos/retorno/dano ou shader/configuracao. Erros de telemetria nao substituem excecoes do gameplay; reentrada do GC durante relatorios nao mede/altera a propria tabela. As rotinas de snapshot/relatorio possuem tempos separados. Logs sao limitados por frequencia, nao por oito ocorrencias ao longo de toda a sessao. Os tempos sao inclusivos; nao somar funcoes aninhadas. Pausas/menus/loading podem produzir gaps; GPU/driver/render e caminhos nativos nao expostos continuam fora da cobertura integral. Instrumentacao ampla adiciona custo; nao usar seus numeros como benchmark sem considerar isso.

14 testes focados aprovados: captura ativa apos1h simulada, encerramento/reexecucao idempotentes, restauracao sem sobrescrever alteracoes posteriores, preservacao de excecao/retorno, contagem de todos os hitches com rate limit, nenhuma chamada nativa extra/alteracao de args, profundidade limitada, GC/report sem reentrada, falha parcial/essencial com cleanup, checkpoints, troca de arma e limite de catalogo/labels. AST valido. Leitor Windows de memoria conferido no processo Python de teste; nao equivale a medicao do jogo. Sem alteracao de mod de gameplay, versao, pacote ou instalacao. Aguardando usuario iniciar a sessao longa; nao afirmar que a captura ja esta ativa.


## Make It Sparkle - conditional Slag modifier
The added +25% Slag Damage is applied by an untracked private helper only while the owning Gaige's Deathtrap is alive and the action skill is running. The capstone retains a TARGET_None numeric preview; its original infusion is preserved. The separate Electrocute indicator and 20% vulnerability for Gaige and Deathtrap do not depend on this helper.

Synchronization uses the existing maintenance at a quarter-second interval plus native action start/end callbacks. Stable helpers require no ActiveSkills scans or modifier reapplication. Cleanup covers action end, death, respec and reset, including pause; stale world contexts are discarded without modifying old actors. Offline validation: 63 focused/adjacent tests passed and Python syntax parsed successfully. In-game comparison before/during/after summoning Deathtrap remains pending. Version unchanged: 1.0.3.


## Buck Up: direct shield recovery (2026-11-19)
Supersedes the original Deathtrap shield-restoration behavior and the unfinished accelerated-recharge experiment. Buck Up retains +20% Shield Capacity; the local Gaige's native WillowPawn.OnShieldDepleted event arms one recovery of 35% of Maximum Shield with a 25-second cooldown. The existing PlayerTick maintenance applies it after native damage scopes finish, avoiding a write that the hit could overwrite. No new timer or continuous shield queries are used.

The native SkillExpressionEvaluator gate already used for the replaced Clap attack also rejects Buck Up's former Deathtrap AI unlock. Remove the experimental animation timing, regeneration multiplier, ally-priority edits and activation guard. Only capacity is an actual passive effect; the restore fraction and cooldown have TARGET_None numeric presentations.

Cooldown reservations precede SetShieldStrength to prevent recursive/duplicate events. Weak owner references and context identities prevent pending recovery crossing travel; cooldowns survive internal resets and use a bounded map. Invalid/zero-capacity shields, unallocated skills, dead pawns and stale pending events do not consume a cooldown. Offline validation: 59 focused/adjacent tests passed and syntax parsed; game validation remains pending.


## Make It Sparkle: passive elemental damage (2026-11-19)
Supersedes the conditional Slag implementation documented earlier. The capstone now has eight native TARGET_Self / MT_Scale outgoing elemental modifiers at +20%, with zero per-grade upgrades: Slag, Incendiary impact, Burn, Shock impact, Electrocute, Corrosive impact, Corrode and Explosive. The native incendiary impact attribute is spelled InstigatedIncindiaryDamageModifier; the Burn channel uses InstigatedIncendiaryStatusDamageModifier. Do not add InstigatedAllTypesStatusDamageModifier on top of these, which would duplicate status bonuses.

The original infusion is preserved. The separate received-damage scope now applies 25% vulnerability to electrocuted targets for Gaige and her owned Deathtrap. The empty Electrocute witness/HUD helper is unchanged. Remove the former active-Deathtrap Slag helper, weak state, quarter-second synchronization and action-end hook; passive native rows need none of that lifecycle. Offline: 58 focused/adjacent tests passed and syntax parsed; in-game validation pending. Restart the game before testing the replaced native modifiers.


## 2026-11-19 - Deferred extra hit still freezes: native parent forwarding

The new installed package logged the deferred-hit startup marker, ruling out the stale-package explanation for this occurrence. PID 31868 / main TID 3132 was frozen inside _dispatch_enchantress_shock -> target.TakeDamage; its scope was already claimed, not cancelled, and its normalized dealt amount matched the requested extra Shock. The dump is Suporte/bl2_hang_20261119_110249.dmp. Preliminary external Python integer decoding truncates values above one 30-bit digit: do not treat those printed UObject addresses as complete addresses.

The WOW64 dump's AMD64-format context has RIP 0x3e6f22 (EXE base 0x260000, RVA 0x186f22), RSI/FFrame 0x253e474, native Node 0x155eb538 and Code 0x35e660c7. A read-only follow-up on the next session resolved the stable native name index 0x27fb to TakeDamage, with outer WillowPawn; the function's script has 2491 bytes. The cursor offset 0x6af is EndFunctionParms (0x16). Its native handler decrements the cursor, so the surrounding execute-until-Return loop cannot advance from this state. The preceding script branch calls GetParent and tests BodyClass.bDamageParent before parent.TakeDamage(ModifyParentDamage(Damage), ...). This locates the stalled branch; it does not yet prove why the cursor was left there or establish a general SDK defect.

Confirmed native interfaces from reflection: GetParent() returns an object; ModifyParentDamage(Damage: float) returns a float. Resolve this path before dispatching only our extra Shock hit, with at most eight actors, cycle detection, current-world/owner checks, enemy/health checks and callback/reset guards. Apply native parent conversion once per edge; use the native parent-forwarding zero hit location. Scope the borrowed pipeline and normalizer to the resolved recipient, rather than the original child. Do not change global BodyClass flags, original gun hits, balance constants, or Potent as a Pony's transfer. Parentless bodies retain the original direct path. No actor scans, UObject allocation, timers or recurring logs are added.

Retain the shared normalizer: replay-and-Block is a hypothesis examined, not a proven cause. The installed hooks stub and SDK hook source explicitly state that POST return overrides do not change the result received by the native caller, so moving normalization to POST and returning a replacement summary would not preserve the mechanic.

59 focused/adjacent tests passed (Enchantress, Pony, Sparkle damage scope and foundation), including parent conversion/chains, missing/invalid/cyclic parents, bounded depth, callback reset/travel and scope cleanup. AST validation and package integrity are checked when building. Offline mocks cannot reproduce Unreal VM cursor handling; a fresh gameplay test is required. Startup marker now includes parent-safe dispatch; one linked-parent confirmation is logged on first use. Periodic stutters remain a separate open investigation.


## 2026-11-19 - Build identity numerical balance

Upshot damage-stack admission now checks native count <15; its native duration extension remains. Cooking reload healing is .06 Maximum Health per effective rank. Helping Hand has only the no-target 90-second rescue preview; remove its damage presentation/dependency and the actual pet multiplier. One shared HELPING_HAND_COOLDOWN constant drives preview, deadline and HUD duration. Rescue scheduling remains unchanged. GORILLA_DAMAGE_PER_RANK=.04 drives both preview and Gaige/pet received-damage scopes. Outburst scoped damage normalization changes only from 2.5/count to 2.8/count; shot deduplication, cap, generation and status application remain unchanged.

Design clarified by the author: the elemental playstyle revolves around managing Outburst charges and strong individual weapon hits; excessive Fire Rate spends the reserve quickly. This is intentional, not a generation fault to compensate by increasing recharge.

92 focused/adjacent tests passed: Upshot, Cooking, rescue/HUD, Gorillas/Sparkle, pet scaling and Outburst damage/shot handling. Existing cases verify the new cap boundary, rank scaling, actual healing, removal of pet damage, cooldown persistence/expiry and remaining HUD duration after reset. Syntax/package integrity checked at build; game validation pending. Restart after installation to discard old native skill definitions and stacks. Version unchanged.


## 2026-11-19 - Outburst cosmetic particle: candidate pending full-gameplay validation

The brief visual-only isolation reported no stutters. The log confirmed the first blocked particle spawn at 19:32:02.798Z; no new nvlddmkm 153 records were found between 19:31:51 and 19:34:38Z. This is a promising result from a short interval with other diagnostic suspensions still active, not proof that all stutters are fixed.

Read-only reflection confirmed the native continuation: damage node7 -> cosmetic particle node5 -> charge-consumption node2. The candidate redirects only node7's default output directly to node2. It preserves the default output identifier, activation delay, consumption/generation math, damage/status formulas, native HUD, the particle asset and all unrelated graph data. The node5 behavior remains in the graph but is no longer reached from that damage continuation. Validate identities, exact asset and both one-link ranges before writing; reject unknown routes and roll back a failed scalar write. Already-applied routes perform no repeated write.

No per-hit hook, timer, particle search or actor scan is added. All ordinary Gaige configurations and callbacks are present in the candidate; earlier diagnostic disabling and synchronization bypasses are not packaged. Version remains 1.0.3. A fresh restart with the complete candidate is required to determine whether this one cosmetic change is sufficient. The source before this candidate is preserved in Suporte/gaige_before_outburst_visual_fix_20261119.py; diagnostics and evidence remain outside the mod package.


## 2026-11-19 - Complete-mod validation of Outburst cosmetic bypass

The user reported no stutters with the complete candidate after a fresh restart, without the earlier isolation scripts. Startup and configuration logs confirmed Evil Enchantress, Electrical Burn, Make It Sparkle, Gorillas, Typecast and the normal Outburst damage/generation settings. No Gaige exception or slow-maintenance entry was recorded. Windows contained no new nvlddmkm 153 records between process start at16:39:09 and the16:44:54 local inspection.

Read-only reflection of that live session independently confirmed node7's default output points to node2, with CauseDamage and SimpleMath consumption identities intact. The cosmetic particle is bypassed without disabling the rest of the module. Retain this narrowly scoped correction; the earlier synchronization/HUD suspensions remain diagnostic tools, not production changes. The observed improvement from those suspensions alone did not justify permanently disabling class-mod synchronization or removing other skills.

Thirty focused offline checks passed before this gameplay test. After validation only the startup wording was changed from candidate to the normal correction marker; AST comparison confirms identical mechanics. The normal1.0.3 archive is rebuilt with its original module/display identity. The currently running validation archive already contains the same gameplay correction, so it is not overwritten while BL2 is open. This validates the tested session, not every map, weapon, co-op scenario or underlying graphics-driver failure mechanism.


## 2026-11-19 - Outburst native scheduling flood and per-shot revision

A later Conference Call session reproduced multi-charge consumption and persistent lag despite the cosmetic bypass. The 60.011-second capture measured 22,394 PRE and 22,394 POST visits to the generation behavior, plus38queue/damage/consume visits. Calls are not charges: the old filter could suppress the math while the graph continued scheduling its default continuation. Repeated bursts from the same Skill instance coincided with periodic225?240ms frame gaps. Diagnostic overhead affects exact timing; this is nevertheless a concrete excess of recurring native work.

The firing counters in that first capture remained empty because the diagnostic pinned one weapon instance while the active instance changed. Those records cannot establish the exact number of physical shots or their one-to-one relation to consumption. The diagnostic now follows weapons owned by the captured pawn and observes native counter writes. No universal ShotID was invented: lightweight-projectile Id and TraceHitInfo.Item identify different things.

The revised graph retains damage7->particle5->consume2, but removes outgoing continuations from consume2, activation11, delay6 and generation8. Native activation still enables its existing HUD helper and no longer reaches the subtract-one consumer. No new native recurring generation delay is started. Only the existing PlayerTick owns a single next-generation deadline; DesignerAttributeDefinition.SetAttributeBaseValue(ContextSource,BaseValue,bSuppressNotify) was confirmed by live reflection before use. Writes notify the native counter/HUD; due-time, rank-cap, paused/stale/reset and write-result guards apply. There is no catch-up burst and no actor/skill scan for generation.

Rejected queue events are also stopped at CompareFloat105, whose graph has explicit0/1/2 outputs and no default continuation. This addresses the earlier mistaken assumption that blocking a SimpleMath body stopped the whole graph. Admitted delayed procs reserve existing stock until native consumption, preventing two in-flight procs from taking the last charge twice. Reservations and decisions are bounded, expire, and clear on reset. Scope-authoritative tokens take precedence over a pending FIFO; late Shared/Extra calls borrow the primary token. The native ProcessInstantHitBullet scope supplies ownership when lightweight bullets report a manager/definition instead of a registered projectile actor. Unknown contexts fail closed.

The original particle asset remains unchanged. It contains13emitter entries with finite required-module loops in the inspected data, including durations up to5s; this does not prove an infinite emitter leak. A separate local game-time limiter permits at most one creation per second, without limiting damage or consumption. The particle's default continuation still consumes the admitted charge when the cosmetic body is skipped. No new particles are searched for on each hit.

Validation covers graph termination and scalar rollback, charge reservation, empty/fractional stock, primary/late-extra grouping, lightweight impact ownership, synchronous/deferred confirmation, generation caps/class mods/pauses/reset, native counter write failures and bounded probes. The subsequent fresh-restart validation below confirms the scheduler, native setter, compare gate and restored visual in the tested Conference Call session. The former baseline and captures are preserved under Suporte; do not install over the running process because its queued native work persists. Co-op remains unvalidated; the owned scheduler currently follows the local authoritative Gaige context.


## 2026-11-19 - Scheduler validation in the complete mod

The loaded 1.0.3 startup marker confirms the full-gameplay scheduler candidate. After a fresh restart with Conference Call, the user confirmed correct consumption and visual, then explicitly reported no stutters or lingering slowdown during or after combat. The 60.000-second read-only capture recorded 34 FireAmmunition calls (plus 34 paired Shared calls), 93 queue visits and 26 downstream damage/particle/consumption visits. The bounded detailed trace retains 15 consumption PRE records, each with a distinct primary-shot token: no duplicate consumption is observed in those records. The 320-record limit means it does not retain all individual shot histories; do not infer a numerical charge delta from unchanged PRE/POST GetValue reads, which may reflect cached native values.

Native generation visits fell from 22,394 in the earlier capture to zero; the owned clock made 32 native stock writes. The capture recorded no diagnostic errors or frame gaps of 100 ms or more. No new Gaige exception appeared in the inspected log and no new nvlddmkm 153 event was found since this process started at 19:14:35 local time. Counts of particle behavior visits include limiter-rejected bodies and are not counts of actual particle creations.

Independent read-only reflection of PID 23772 confirms zero outgoing links from consume2, delay6, generation8 and activation11, while damage7 still leads to particle5 and particle5 to consume2. Evidence is preserved under Suporte/gaige_outburst_scheduler_validation_20261119.json, its _sdk.log snapshot and gaige_outburst_scheduler_live_20261119.json. The normal archive is rebuilt with standard display identity and byte-identical Python source to the tested candidate. It is not installed over the running game. This is a successful single-session test, not a guarantee for every weapon, map, co-op case or graphics-driver condition.


## 2026-11-19 - Outburst initial wait and repeat interval; damage audit

OUTBURST_INITIAL_DELAY is now 1.5 seconds and OUTBURST_GENERATION_INTERVAL is 0.65 seconds. New/reset world contexts and confirmed positive weapon hits use the initial delay; each subsequent generation deadline uses the interval. For an uninterrupted sequence beginning at t=0, charges arrive at 1.50, 2.15, 2.80 seconds, etc. The existing game-time clock still performs no catch-up burst and no per-frame designer reads/writes before due. The disconnected native Delay scalar is kept consistent with the interval; none of its output routes is restored. No new hooks or timers are added.

Read-only inspection of the running session confirms the global scaler is approximately 1.05 and the extra linear level coefficient is 0.02 (native float32 representation). Native Outburst has a 3.2 individual damage coefficient and uses Init_InterspersedOutburst_DamageCalc -> Init_PlayerSkillDamage -> Part2/AdditionalDamagePerLvl. With G as effective player level (68 or 80+OP10=90), damage before build bonuses and target mitigation is:

D_one_charge(G) = 2.8 * 3.2 * 8 * 1.05^G * (1 + 0.02*G).

At 68: native individual damage is about 1,667.34; the mod gives 4,668.55 extra damage per consumed charge. At effective 90: 5,786.75 native and 16,202.91 after the mod. This is level-scaled fixed skill Slag damage, not a percentage of the triggering gun hit, and is independent of the stored stack total. The native stored CauseDamage formula from the live snapshot is 28,344.70117 with last consumer input 17, consistent with approximately 1,667.335 per native stack at 68 (float32 rounding). Such separate reads are not an atomic final-hit measurement.

The added Make It Sparkle elemental modifier can further increase this Slag damage; Strength of Five Gorillas and the electrocuted-target vulnerability apply separately in the existing scoped pipeline. For example, +20% elemental damage and Gorillas 5/5 (+20%) give approximately 6,722.72 at 68 and 23,332.19 at effective 90, before target mitigation; an electrocuted target adds another factor of 1.25. Other equipment and target modifiers change the final hit. Skill rank raises capacity and Slag Chance, not this individual damage coefficient.

Raw inspection and inputs are preserved in Suporte/gaige_outburst_damage_formula_20261119.json and gaige_outburst_damage_inputs_20261119.json; the reusable reader is inspect_gaige_outburst_damage_external.py. Forty-eight focused Outburst/scheduler/shot tests passed, including distinct initial/repeat boundaries and renewed initial wait after confirmed damage. Syntax and normal package integrity checked. Version remains 1.0.3; new timing awaits a fresh gameplay test after updating. The installed scheduler validation stays untouched while the game is open.


## 2026-11-19 - Pony 4%, Outburst 1.9 seconds / 3.3x and Fire Rate review

PONY_DAMAGE_PER_RANK changes from .06 to .04; the same constant drives the damage preview and the separate Deathtrap multiplier. Health remains +10% per rank and transfer remains 5% per rank. OUTBURST_INITIAL_DELAY changes from 1.5 to 1.9 seconds; OUTBURST_GENERATION_INTERVAL remains .65. The existing native damage normalization becomes 3.3/count instead of 2.8/count. Generation, stock reservations, comparison gate, per-shot identities, rollback and the visual quota remain unchanged. There are no new runtime callbacks, reads or writes.

The revised damage calculation before build/target modifiers is 3.3*3.2*8*1.05^G*(1+.02*G): approximately 5,502.22 per consumed charge at effective level 68 and 19,096.28 at effective 90 (80+OP10). The earlier 2.8 calculations are historical. Source change and previews are covered by 60 focused Pony/Deathtrap/Outburst/scheduler tests, all passing. The newly requested balance still requires gameplay after updating; prior successful gameplay validated the scheduler mechanics, not these new numbers.

Fire Rate review: Better Half, Discord and the Electrical Burn helper modify D_Attributes.Weapon.WeaponFireInterval through the normal scale modifier mechanism. Positive Fire Rate skill bonuses add in that common group: Better Half at 5/5 and half-or-less magazine gives +40%; Discord gives +50%; considering these two alone gives +90%, not +110%. In the bonus-only case F=F0*(1+B), and interval=interval0/(1+B). A base 10 shots/second becomes 19; a 0.1-second base interval becomes approximately 0.05263 seconds. The same additional percentage has a smaller relative improvement when the existing sum is high (10->15 versus 15->20 for successive +50-point bonuses), while it still adds the same absolute shots/second relative to the fixed base.

This reciprocal conversion explains why increasing a rate can give a diminishing reduction in time: +100% Fire Rate doubles shots/second and halves the interval, just as +100% Reload Speed or Cooldown Rate halves the corresponding time in the simple rate model. Native resistance instead converts the resistance sum into a fraction of damage taken; 100 resistance points are not immunity. Different attributes, scopes, weapon-specific firing modes and modifier types require separate inspection; do not infer every gear effect or penalty from the positive-only skill formula.

Read-only live evidence is Suporte/gaige_fire_rate_attributes_20261119.json. It identifies all three relevant native skill rows and captures one current weapon with base interval 0.1923076957, evaluated interval 0.1751278341 and a single scale modifier -0.09809897095, consistent with base/(1+0.09809897095). This confirms the sign/inverse behavior for that snapshot; it is not a new combined-buff firing benchmark. No gameplay data was written by this review.


## 2026-11-19 - Swap speed migration and separate native Electrical Burn feedback

With Claws configuration removes any prior WeaponSwapTimeMultiplier row and its legacy GR_WeaponSwapSpeed presentation. It retains the native melee effects, .04 melee-per-Anarchy resolver, attack behavior, healing and the fixed .35-second FFYL decay extension. A separate static GR_FFYLDecayInterval presentation preserves the remaining interval information.

Discord configuration now requires the existing WeaponSwapTimeMultiplier and Att_Anarchy_NumberOfStacks definitions. Its main definition receives only a TARGET_None presentation row; Discord_Active receives the actual TARGET_Self MT_Scale modifier. Base reads current Anarchy with scale -.0075 and upgrade is zero, so the added swap bonus is .75% per stack (37.5% at 50), only while native Discord is active. This uses the native designer-attribute path, with no new Python timers, hooks or per-hit maintenance. Existing rows are compared and replaced in place without accumulating duplicate effects. Native activation/deactivation and stack consumption remain responsible for the Discord lifecycle; refresh after stack changes still needs confirmation in the next gameplay test.

Annoyed Android's existing passive and reload-helper rows both change from .05 to .07 per effective rank. The helper adds the same amount as the passive, giving .14 per rank during reload and for 6 seconds after completion. Deathtrap's original row, native class-mod support, expiry and existing HUD allocator are unchanged.

Read-only live reflection identified GD_Tulip_Mechromancer_Skills.LittleBigTrouble.ElectricalBurn_Feedback, linked by the native main skill's TrackedActiveSkills. This feedback definition has TrackedSkillType 2, no effects/events/provider and no further tracked children. Configuration now sets only its TrackedSkillType to TRACKEDSKILL_Untracked; native parent references, proc behavior and damage stay intact. It does not alter GR_FireRateBuff or GR_FireRateHUD, which continue to show the added 10-second buff using a free HUD slot. The feedback object is a required dependency, so missing assets keep configuration pending instead of silently claiming success.

59 distinct focused/adjacent checks passed across Discord, With Claws FFYL/migration, Android and its HUD, Electrical Burn and its HUD. The first run found one stale Android doubled-bonus expectation (.10 instead of .14 per rank); after adjusting it, the affected Android and Claws modules passed. Mocks verify targets, coefficients, idempotence and preservation; they are not an in-game confirmation. Syntax and package integrity are checked. Version stays 1.0.3; restart after updating to replace native definitions and remove any previously registered proc icon.


## 2026-11-19 - Electrical Burn fully replaced by elemental damage buff

The author accepted an independent early-tree trigger and explicitly removed the original effect. The main definition now has only the Gun Damage/Fire Rate TARGET_None preview rows and presentations; DamageEvents/KillEvents are empty, BehaviorProviderDefinition is None, native tracked children are detached and the main definition is untracked. The original shock-to-burn proc and chance preview no longer run. No proc-chance resolver or native feedback object is required by configuration. The gameplay helper preserves +.12 Gun Damage and +.05 FireInterval scale per effective rank (displayed as -5% Fire Rate), now for BURN_BUFF_DURATION=8 seconds. One constant drives deadlines, native duration and the shared HUD's Burn branch.

The existing AdjustDamage POST observer calls _capture_burn_damage. It requires positive finite health/shield damage, a living local Gaige source, an enemy in the same world and exact player-controller authorship. DamageType is read from GetDamageTypeDef and classified with EDamageType Incindiary/Shock/Explosive/Corrosive/Amp; physical, unknown and healing types are rejected. This handles native elemental variants without classifying asset names and includes Outburst Slag. Deathtrap and allied controllers are excluded. Killing hits can qualify; the target need not remain alive after a confirmed hit.

The callback only queues one weak owner/context packet, coalescing a frame's events. _process_burn_damage consumes it in the existing player tick before routine throttling, validates context/time again and uses the existing buff grant/refresh path. No skill activation occurs inside the damage callback. No new hook, actor search, damage replay, status-array scan or recurring timer is added. Active instances refresh rather than stack; busy-manager, delayed-publication, rank, travel, death, respec and callback-reset protections remain. Cleanup/reset discard pending damage.

The former Burn PRE/POST status snapshot and confirmation functions are removed. More Pep keeps its own scoped duration handling, and the existing Sparkle status observer remains called even with no Pep frame. The original shared HUD allocation and other skills' durations are unchanged.

Native field and enum spelling were checked against the public SDK header: https://github.com/McSimp/Borderlands2SDK/blob/master/src/GameSDK/WillowGame_classes.h (UWillowDamageTypeDefinition.DamageType and EDamageType). In particular Incindiary is the native spelling and Amp is Slag; no guessed method or numeric fallback is used.

81 distinct focused/adjacent checks passed across Electrical Burn/HUD, foundation, Outburst, More Pep and Sparkle damage scope. Existing lifecycle tests were preserved and adapted to the new trigger; added tests cover all five elements, shield-only damage, deferred activation, coalescing and reset. One initial failure was a stale 10-second expiry expectation and was corrected to 8 seconds. This is offline validation, not a new in-game success claim. Version remains 1.0.3; restart after updating to discard old native graphs and feedback instances.


## 2026-11-19 - Electric Cherry 12-meter radius and 2.5x base damage

_configure_cherry sets the nova's RadiusFormula absolutely to 1200, with scale 1 and no attribute/initializer binding, using the project's 100-units-per-meter convention. It copies only when the radius differs and never repeatedly multiplies the live radius. CHERRY_RADIUS=1200 and CHERRY_DAMAGE_MULTIPLIER=2.5 make the two requested values explicit.

The existing validated damage scope now applies to both partial and empty reloads: factor 2.5 for partial, 2.5*3=7.5 for empty. Both DamageFormula and StatusEffectDamage are scaled inside the existing PRE/POST scope after native damage bindings have supplied level/rank formulas, then restored. No global damage initializer is multiplied, no new hook/timer/scan is added, and Outburst's neighboring branch stays unchanged. Local ownership, allocated source, death/weapon validity, finite values, nested callbacks, foreign events, rollback and preservation of external changes remain guarded. Passive +20% Reload Speed and the native reload graph remain.

29 focused/adjacent checks passed (Cherry 12, Outburst 17), including both reload types, nested/foreign scopes, restoration, nonfinite data, missing dependencies and repeated configuration. AST/package checks passed. Version stays 1.0.3. Radius and damage still require gameplay confirmation after restarting with the updated package.


## 2026-11-19 - Outburst charge gain on confirmed status application

The existing More Pep ApplyStatusEffect PRE/POST bindings now also scope a separate Outburst confirmation observer. It uses the allocated Outburst source and current local authoritative Gaige, native controller/pawn ownership (including the existing spreading/damage-causer resolution pattern), a same-world enemy and weak component/definition/owner references. Self, friendly, foreign and Deathtrap applications do not qualify. Status types are not restricted to damage-over-time elements: the request applies to status effects on enemies generally, with native STATUS_EFFECT_Shock awarding two instead of one.

Before/after snapshots inspect only the applying target component's matching definition and owner entries. A new active entry or an observable duration/elapsed renewal confirms a gain; failed/resisted or indistinguishable no-change applications do not. For example, refreshing an already identical elapsed-zero entry again in the same frame cannot be proven by these snapshots and fails closed. A root-call ledger shares baseline and credited deltas across nested applications so a child success cannot also be credited by its parent. Ledger data is discarded when the root call exits; reset invalidates active frames.

Confirmed gains add to one bounded pending packet for the current owner/world/pawn context. No counter is written inside the status callback. The existing PlayerTick generation function consumes pending gains even before the passive deadline, combines them with a due passive increment, clamps to 5*effective rank and performs a single changed native SetAttributeBaseValue write/readback. Status gains do not restart or accelerate the passive clock. There are no new hooks, native recurring delays, actor searches or damage replays. Existing stock reservations, per-shot consumption, visual limiter, initialization and reset guards remain.

Native Slag application from Outburst is eligible like another owned status: this may refund a charge when Slag is actually applied, but does not recursively fire Outburst because only the counter is queued. If a build sustains many confirmed Shock applications, it may sustain the reserve; this is a balance consequence, not extra passive clocks.

89 focused/adjacent checks passed: 80 existing Outburst scheduler/configuration, More Pep, Electrical Burn and Sparkle-scope cases, plus 9 new tests for status gains, renewals, failed attempts, nested deduplication, batch/cap, authorship, reset, preserved passive timing and merged due writes. Syntax/package integrity checked. Version remains 1.0.3; in-game confirmation of the native status snapshots and HUD counter is still required after updating/restarting.


## 2026-11-20 - Wires elemental channels without double counting

_configure_wires accepts the native two-row layout or the expanded eight-row layout. It resolves all required attributes before mutation and builds one TARGET_Self / MT_Scale row per unique channel. The native Shock impact row gets .05 per effective rank, Shock status gets .10, and the other six channels from SPARKLE_ELEMENTAL_ATTRIBUTES get .03. Those channels are Slag, Incendiary impact/Burn, Corrosive impact/Corrode and Explosive. No additional all-element/all-status scalar is stacked onto Shock. In 5/5 the skill itself therefore grants 15% elsewhere, 25% direct Shock and 50% Electrocute, before independent bonuses from other skills/equipment.

The private GR_ElementalDamage presentation reads a .03 non-Shock channel; the existing Shock and Electrocute presentations read their own totals. The presentation array is explicitly Elemental/Shock/Electrocute. Grade and per-grade values match, supporting class mods without double application. Definition repair accepts late two-row native replacements, invalidates only Wires live signatures, and keeps the cached no-lookup/no-write maintenance fast path. No hooks, timers or actor scans were added; Make It Sparkle was not changed.

16 focused/adjacent tests passed (Wires 10, Sparkle elemental 6), including ranks 1/5/11, unique channels, preview order, stable float32 coefficients, missing dependencies, targeted repair and cached maintenance. Syntax/package integrity validated. Version remains 1.0.3; gameplay verification remains pending after update/restart.


## 2026-11-20 - The Better Half returns to 10% per rank

_configure_better_half changes both native arithmetic operands from .16 to .20, producing .20*clamp(magazine_fraction,.5,1)-.20. This is zero at full magazine, -.05 at 75%, and -.10 at half or below per effective rank. The independent maximum preview changes from .08 to .10. Bounds, resolver structure, presentation isolation, native sign, constraints and class-mod support remain unchanged; no hooks, timer or recurring checks are added. All 7 focused Better Half tests passed; syntax and archive validated. Version remains 1.0.3. Gameplay confirmation after update/restart remains pending.


## 2026-11-20 - Electrical Burn nonlinear rank curve

The supplied rounded table is reproduced by C(r)=(1+.032*r)/(1+.12*r) for ranks 0..10. Damage continues linearly at +.12*r, so isolated firing DPS is 1+.032*r. Beyond 10, C(r)=.60-.01*(r-10); damage still gains .12 per rank. At 11 this gives .59 cadence, 2.32 damage and 1.3688 isolated firing DPS. This is a model of this skill alone, excluding other additive Gun Damage/Fire Rate groups, weapon firing modes and reload time; it does not promise the same DPS increase in every build. A defensive 1% minimum cadence prevents hypothetical unsupported ranks at/above 69 from reaching a zero/negative divisor. Normal 1..11 class-mod ranks do not approach that floor.

The native WeaponFireInterval coefficient must be 1/C(r)-1, not the displayed loss 1-C(r). _burn_rate_upgrades constructs cumulative native BonusAttributeModifierUpgrade deltas (GradeToApplyAt, Modifier) after the rank-1 base, with zero regular per-grade interval upgrade. This is evaluated by native skill grade handling, with no new combat hook, tick polling, manager scan or per-hit rank computation. The Gun Damage row has an empty bonus-upgrade list and remains +12% base/per-grade. The bounded 68-entry progression handles every extra rank until the safety floor, rather than silently stopping at 11.

A private zero AttributeDefinition, NoContextNeeded resolver and ConstantAttributeValueResolver provide an independent TARGET_None / MT_PostAdd preview. Its own grade upgrades show C(r)-1 with one decimal place and a positive sign style (the value itself is negative). It is constructed without a gameplay template to avoid inheriting weapon interval resolvers. In-game values should therefore show -27.5% in 5/5, -40% in 10/5 and -41% in 11/5, rather than the native +37.93%, +66.67% or +69.49% interval coefficients. _burn_effect_signature includes grade rules and bonus entries so reconfiguration migrates older linear rows without repeated assignment.

The field layout and full struct path WillowGame.SkillDefinition.BonusAttributeModifierUpgrade were checked in the public SDK header WillowGame_structs.h: GradeToApplyAt:int, Modifier:float. Source: https://github.com/McSimp/Borderlands2SDK/blob/master/src/GameSDK/WillowGame_structs.h . Math-resolver enums were also inspected during investigation; the final implementation uses native grade upgrades instead of adding resolver math to every evaluation.

33 focused Electrical Burn/HUD checks passed, covering all ranks 1..10 against the supplied table, isolated DPS, rank 11/12/20/30 progression, independent previews, migration/idempotence and the existing trigger/refresh/queue/cleanup/HUD cases. Initial failures were fixture omissions (make_struct and UObject path), fixed in the mock without dropping test cases. After removing the preview gameplay template, the three affected preview/curve/HUD cases passed again. These tests model cumulative bonus upgrades; actual native application and menu preview at ranks 5 and 11 still need gameplay confirmation. Version remains 1.0.3; elemental trigger, 8-second duration and rescue/other skills remain unchanged.


## 2026-11-20 - Electrical Burn revised user table: +15% damage / +5-point isolated DPS

Supersedes the preceding +12%/.032 balance. BURN_GUN_DAMAGE_PER_RANK=.15 and BURN_DPS_PER_RANK=.05 now give C(r)=(1+.05*r)/(1+.15*r) through rank 10. This reproduces the displayed rounded table while avoiding accumulation of its rounding errors. Rank 5: 1.75 damage, .7142857 cadence and 1.25 isolated firing DPS. Rank 10: 2.50 damage, .60 cadence and 1.50 DPS. Beyond 10, the existing .60-.01*(r-10) cadence branch remains, with damage still +15% per rank; rank 11 gives 2.65 damage and .59 cadence. The existing hypothetical-rank safety floor remains.

Native interval upgrades, isolated actual-rate preview, elemental damage trigger, 8-second refresh, deferred activation and HUD are unchanged. Only the two curve constants and startup wording changed in gameplay code. All 33 focused Burn/HUD tests passed with the new table and damage expectations. AST/manifest/package CRC and source bytes verified. Version remains 1.0.3. This confirms the model and code paths; native grade-upgrade behavior and final in-game DPS still await gameplay verification. Other damage/rate bonuses and reload time are outside the isolated-DPS model.

## 2026-11-22 - Gaige 1.0.4: distribuicao de poder em Ordered Chaos

Anarchy: ANARCHY_GUN_DAMAGE_PER_STACK=.025 no resolvedor nativo Att_Anarchy_GunDamagePerStack (antes.04). Preservados50stacksbase,Preshrunk,penalidadedeaccuracy,geracao,Discord/FFYL,reloadfora decombate eHUD.

Death From Above: efeito antigo decritico removido. Nova parcela nativa WeaponDamage MT_Scale usa Att_Anarchy_NumberOfStacks comoBaseValueAttribute e escala .025*.08=.002 por rank por stack. Soma com a parcela deAnarchy no mesmo grupo nativo de dano dearma: .025*N+.002*r*N = .025*N*(1+.08*r). Nao multiplicar todo o dano dearma nem alterar um resolvedor global por jogador. PerGradeUpgrade preserva ranksefetivos; em5/5Anarchy ganha40% sobre seu proprio bonus =>3.5%/stack;50stacks=125%baseou175%comDFA5. PreviewTARGET_None mostra8%porrank, semacumulos embutidos; footerAnarchy Gun Damage Bonus. BAutoUpdateContexts e intervalo.25 nativos existentes mantidos; semnovoshooks/timers/consultas de combate. Posicao atual deDFA/NthDegree preservada, semcritico/novas/explosoes/condicao devida.

Discord: +40% Critical Hit Damage fixos. Pai tem linhaTARGET_None paraUI; filho_Active possui linhaTARGET_Self, usando o mesmo indicador nativo do efeito de regeneracao quando presente. PerGradeUpgradezero evita escalar o40% porrank/stacks. Apresentacao critica privada estaticacomKEEP_ALIVE, semduplicacao; conservarcadencia50%,accuracy115%,regen5%,swap.75%/stack econsumo2.2s. Descricao superiorsemvalores efooterCritico atualizados. A intencao e deslocarpoder paraDFA/toggleDiscord; equivalencia deDPS com versaoanterior nao foi presumida.

23 testes focados Anarchy/DFA/Discord aprovados, comformulaporrank/stacks1/5/10/11, idempotencia, migra?aodecache nativo, ganhozeroquandoDiscordinativo, UI eintervalodeconsumo preservado. AST/TOML e pacote de seis arquivos1.0.4 conferidos; nenhum mod instalado na sessao. Testar no motor apos reiniciar: Anarchy2.5%/stack, DFA5/5 elevando para3.5%, antigo bonuscritico ausente, Discord dando40% somente enquantoativo, COM eUI. Sem alegar validacao decoop ou deequilibrio real.


## 2026-12-07 — Outburst status recovery limiter

Chance is now OUTBURST_SLAG_CHANCE_PER_RANK=0.04 in the native damage behavior and both ranked presentation coefficients. `_outburst_runtime.status_next` tracks the shared 0.5-second status-recovery interval with world time. Begin rejects eligible-context cooldown events before status snapshots; finish rechecks after nested callbacks, then claims only a confirmed application. Each activation grants1 stack or2 for shock, independently of multiplicity in a single native application. Failed applications do not claim the interval; rejected events do not postpone it. Runtime reset/clock rollback clears the interval. Passive generation and shot/visual scheduling are untouched.61 targeted configuration/status/scheduler/shot tests passed. Game validation pending; no new hooks or timers.


## 2026-12-07 — Motor Mama bike death guard

External live CPython reading found the stalled call in _dispatch_enchantress_shock → target.TakeDamage, with Shock already claimed/applied, AIClass CharClass_Iris_MotorMamaBike. Internal evidence: Suporte/Hang_Gaige_20261207/ANALISE.md. Native stack scanning is heuristic; precise inner engine stall remains undetermined. Prevent this exact synthetic lethal transition by capping only the bike extra hit to shield+max(0,health-1), skipping zero/invalid damage before borrowing a pipeline. No health write/death-graph edit or other-enemy restriction. Existing linked-parent resolution and deferred bounded queue remain.61 focused tests passed; fresh in-game encounter still required.


## 2026-12-07 — Outburst target tiers / Electrical Burn sign

Outburst still scales the native pre-bound damage formula by factor/stored_count. The factor is now2.25 for regular enemies and5 for a boss-or-champion. `_begin_outburst_hit` retains a weak target in the existing hit frame; confirmed deferred hits carry it in their token. The successful duplicate gate passes that weak reference into the existing admission packet. The damage scope selects the same ready/unreleased packet key used by consumption. Duplicate pellets cannot replace its target. No new proc, hook, attack or periodic scan.

Classification uses confirmed native IsBoss/IsChampion, with verified AIClass.bBoss and BalanceDefinitionState.BalanceDefinition.Champion fields as fallbacks. Traverse only a linked damage parent's chain, bounded to8 with cycle/world/deletion checks. No durable actor cache. Exceptions, expired packets and unavailable targets fall back to2.25 and still normalize by stored_count; a failed classifier must never leave the full-stockpile native damage unnormalized. The group is the game's boss/champion classification, not every named enemy by display name; special unflagged bosses require further per-case validation.

Electrical Burn's preview already contained negative Fire Rate fractions, but SIGNSTYLE_Positive forced a positive display. Use SIGNSTYLE_AsIs for that presentation alone, keeping Gun Damage positive and every gameplay coefficient unchanged.113 focused/adjacent tests passed, including tiers, linked parts, stale targets, classification failure, deferred events, duplicate projectiles, charge recovery, nonlinear Fire Rate and HUD. Native verification remains pending.


## 2026-12-07 — Electrical Burn: conditional elemental amplification

The old nonlinear cadence/Gun Damage implementation was removed. The main skill now has only a5%/rank TARGET_None preview. Its old private GR_FireRateBuff definition is emptied and retired; reconciliation deactivates an old instance without retaining native snapshots after callbacks. It is no longer a gameplay buff dependency.

A bounded128-entry weak target/component ledger observes the existing ApplyStatusEffect POST hook regardless of author and can discover already-active statuses on targets actually damaged by Gaige. No actor enumeration is added. Known targets skip repeated component/opinion lookups per pellet. On the existing safe tick, at most once per0.25 s, discard stale/dead/friendly/world-mismatched witnesses and stop status-list reading at the first living witness. Native status expiration determines the deadline; death/removal detection can lag up to the quarter-second check. Multiple statuses do not add bonuses. Initially pre-existing statuses on unobserved enemies are discovered when Gaige hits them; no world-wide retroactive scan is used.

While the witness is valid, the existing generic received-damage scope composes(1+Gorillas)*(1+Sparkle)*(1+ElectricalBurn) for Gaige's elemental outgoing damage only. GetDamageTypeDef is reused from the caller; eligible native types are Fire/Shock/Explosive/Corrosive/Amp(Slag), including their status sources. Physical damage remains unaffected by Electrical Burn. Elemental weapon impact and Outburst remain separate damage instances, each with one amplification; no synthetic TakeDamage is introduced. Deathtrap retains its separate branch and does not inherit this player skill. Existing scope nesting, immunity and restoration guards remain.

The HUD uses the existing original skill icon and a visual-only instance lasting until the current status-witness deadline; it does not require an active gameplay helper. Respec/travel/disable clear witnesses and feedback, preserving callback boundaries. Old8-second timer, per-rank Gun Damage and Fire Rate coefficient/upgrades removed.171 targeted/adjacent tests passed, followed by34 affected checks after the final optimization. Includes class-mod ranks, any-author/non-elemental statuses, failed application, expiration/removal/death, infinity, cache reuse, composition, all elemental channels, Bullet/Skill/StatusEffect instances, physical and foreign damage, full HUD, refresh/cleanup, reset and neighboring skills. Native validation remains pending.


## 2026-12-07 — Electrical Burn7% and retained HUD indicator

BURN_ELEMENTAL_AMP_PER_RANK=0.07 drives both damage and ranked preview. The existing GR_FireRateHUD visual-only definition retains the original skill icon and follows the status-witness deadline; no new native art or helper was required.21 targeted effect/HUD tests passed. Floating-point percentage comparisons use tolerance (0.07*5 can be represented as0.35000000000000003); no gameplay rounding was added. Version1.0.8; game confirmation pending.


## 07/12/2026 — Outburst: limite fixo e dano por rank (1.0.9)

Pedido: 25 cargas em qualquer rank; base 2x, com +25% por rank contra bosses/badasses. Fórmula implementada: comum = 2; prioritário = 2 * (1 + 0,25 * rank efetivo). Ranks 1/5/10 resultam em 2,5x/4,5x/7x. Rank de mod de classe entra por `_damage_rank` no proc admitido, sem nova busca global ou hook. Classificação nativa e pais de partes vinculadas preservados. A normalização pelo estoque continua antes de aplicar o fator, sem multiplicar dano por cargas armazenadas.

Limite 25 aplicado ao comparador nativo, geração passiva e recuperação por status. Preview inferior agora mostra +25% por rank contra inimigos poderosos e máximo 25; chance de slag segue 4% por rank. Consumo por disparo, VFX limitado, atraso inicial 1,9 s, intervalo 0,65 s e cooldown de status 0,5 s preservados. 69 testes focados passaram: preview, COM, limite, geração, dano, classificação, duplicatas, consumo e recuperação por status. Sintaxe/TOML e pacote conferidos; validação no jogo pendente. Não instalado automaticamente.


## 07/12/2026 — Outburst: apresentação duplicada e percentual incorreto (1.0.10)

Relato com imagem: rank 10 exibia Damage against Powerful Enemies +1000%, Maximum Stacks 25 e uma segunda linha Max Stacks 3. A configuração anterior reutilizava a apresentação/atributo nativo WeaponDamage e acrescentava o preview de slag à lista inteira, deixando apresentações antigas visíveis. Correção: GR_PriorityDamageDisplay privado clonado do atributo de preview zero já existente; GR_PriorityDamage privado com percentual positivo, início no rank 1, intervalo 1, sem BonusUpgradeList e TARGET_None. SkillEffectPresentations agora contém somente o novo preview (inclui Maximum Stacks 25 literal) e GR_SlagChance; não altera a apresentação nativa compartilhada. Valores esperados: +25%/rank, +125% em 5, +250% em 10. Fórmula de dano continua 2*(1+0,25*rank), limite fixo 25 e one-shot gate/VFX preservados.

70 testes focados passaram, incluindo regressão com apresentação residual e metadados de rank antigos; sintaxe, TOML e pacote de seis arquivos conferidos. Ainda depende de confirmação visual no jogo; não houve instalação automática.


## 07/12/2026 — Electrical Burn acumula dano de arma (1.0.11)

Electrical Burn concede um acúmulo por aplicação ou renovação de status confirmada de Gaige em um inimigo. Cada acúmulo dá +5% de dano de arma por rank efetivo por 6 s. Limite de cinco. Uma aplicação no limite substitui apenas o acúmulo mais antigo. O HUD mostra a contagem atual.

A confirmação usa a comparação de status no hook existente e deduplica chamadas aninhadas. O modificador nativo WeaponDamage é introduzido no tick seguro com grau efetivo igual a rank × acúmulos. O efeito anterior de amp elemental foi removido do caminho de dano. Os 56 testes focados passaram, incluindo expiração independente, HUD, status rejeitado e chamadas de More Pep, Outburst e Gorillas. A confirmação no jogo continua pendente.


## Electrical Burn na 1.0.12

Todos os acúmulos usam um prazo compartilhado de 8 s, renovado por uma aplicação de status confirmada de Gaige mesmo no limite de cinco. O bônus e o HUD usam o mesmo prazo. Após expirar, a próxima aplicação começa em um acúmulo. Os 19 testes focados passaram. Validação no jogo pendente.


## Regeneração de Gaige na 1.0.13

Cooking Up Trouble passa de 5% para 6% da vida máxima por rank ao concluir a recarga. Helping Hand concede 2% da vida máxima por segundo durante a invocação ativa, em pulsos da manutenção existente. A cura usa tempo de jogo entre amostras da mesma invocação, respeita a vida máxima e para em FFYL. O resgate continua com cooldown de 90 s. Os 47 testes pertinentes passaram. Validação no jogo pendente.


## The Stare na 1.0.15

Retirados o passivo de +30% de dano de status e sua apresentação. A aplicação confirmada de Ignite, Corrosion ou Slag por Gaige agenda Electrocute no alvo, com a base lida por GetStatusEffectBaseDamage antes das resistências. O tick reaproveita a definição nativa de choque e uma fonte privada com a base copiada. A autoria é da Gaige. A fila é limitada e valida novamente o alvo, a habilidade e a imunidade de chance de choque. O choque produzido fica fora do gatilho de The Stare. Os 39 testes focados passaram. A aplicação, o dano e as interações nativas ainda precisam de confirmação no jogo.


## Balanceamento de Gaige para raids na 1.0.16

Made of Sterner Stuff dura 10 s, inclusive para o indicador no HUD. Outburst gera a primeira carga após 1 s e as seguintes a cada 0,5 s. Electrical Burn passa a 4% de Gun Damage por rank por acúmulo. Make It Sparkle troca os modificadores elementais aditivos por amp elemental de 20% para Gaige, no escopo de dano existente. Com a vulnerabilidade de 25% em alvo eletrocutado, o fator dos dois efeitos é 1,20 × 1,25 = 1,50. Os 130 testes focados passaram. Validação no jogo pendente.


## Engasgos em Terramorphous e GaigeRebalance 1.0.18

No dia 07/12/2026 o usuário relatou pausas que se recuperavam sozinhas. A sessão carregou GaigeRebalance 1.0.17. O log System registrou nvlddmkm 153 às 17:05:04.348 e 17:05:13.538, hora de São Paulo, em Device Video3 e GPUID 1000. O SDK não registrou exceção no intervalo consultado. Sem captura contemporânea das pausas, a relação com The Stare ou com os erros gráficos continua aberta.

Correção preventiva de The Stare: uma aplicação nativa por atualização quando alvo, região, classe de fonte e dano base são idênticos. Aplicações diferentes continuam separadas. O efeito e sua fonte privada são resolvidos uma vez por lote. Os 40 testes focados passaram. A estabilidade da luta ainda precisa de confirmação no jogo.


## Interspersed Outburst na 1.0.19

O vínculo nativo de Owner com um projétil identificado tem prioridade sobre a arma em disparo. A reinicialização do mesmo projétil preserva o disparo original, e tiros instantâneos sem um projétil registrado exigem um escopo ativo coerente. Retiradas as buscas pelo último disparo e pelo primeiro impacto pendente. Impactos de origem indeterminada não gastam carga. O alvo capturado na reserva determina o multiplicador contra inimigos poderosos.

O comparador exige a reserva do impacto atual. O grafo nativo conserva o atraso antes do dano para evitar disparar CauseDamage dentro do próprio callback de impacto. O POST confirma a execução antes de liberar o visual e o consumo. A reserva é única e expira em 0,5 s. As referências fracas aos nós protegem a transição em que as referências da sessão são reiniciadas. Com dois impactos identificados sobrepostos, o segundo só pode abrir uma reserva depois que a primeira sair de processamento.

O efeito original só é autorizado para o alvo ou o controlador vinculado à reserva e enquanto a arma original estiver equipada. O próximo efeito espera o fim do componente observado, com intervalo mínimo de 1 s. Sem ativação observável do componente, o intervalo de proteção é de 8 s. O controle visual é independente do efeito de dano e do estoque. A captura de 60 s agora conta POST efetivamente executados e eventos ActivateSystem do template.

Os 122 testes focados passaram, com regressões para filhos atrasados, impacto órfão, fórmulas, expiração, repetição, dano bloqueado, troca de arma, reset e conclusão do emissor. O BL2 ainda precisa confirmar a visibilidade na Conference Call e na Sand Hawk, a cadência de consumo e a estabilidade. A revisão não estabelece a origem dos eventos nvlddmkm 153.


## Interspersed Outburst na 1.0.20

A captura do dia 07/12/2026, com a versão 1.0.19 instalada, registrou eventos de impacto e fila sem registro de disparo, sem passagem pelo dano nem pelo consumo. A captura ampliada registrou 42 chamadas efetivas a AddProj e 224 tentativas da fila em 10 disparos. Na Conference Call, o gerenciador de projéteis leves lançou os projéteis durante FireAmmunition e o impacto posterior declarou a própria WillowWeapon como DamageCauser. Os impactos ocorreram fora do escopo original de disparo. A primeira captura, com a Lyudmila, também registrou o impacto fora desse escopo.

A correção registra um lançamento confirmado de AddProj dentro do disparo primário. Quando o impacto de bala informa apenas a arma, ele pode usar esse registro por até 0,5 s em tempo de jogo, desde que o lançamento anterior da mesma arma esteja fora da janela. Assim o impulso de um projétil que não informa sua origem não disputa duas reservas. Projéteis físicos e impactos vinculados diretamente ao disparo continuam usando suas identidades. O registro é por arma, com o limite que já existia. Não há novo timer, varredura ou efeito nativo por pellet.

126 testes focados passaram, incluindo lançamento nativo mais impacto tardio, agrupamento de pellets, sobreposição ambígua, status, lançamento rejeitado e expiração. O pacote recompilado ainda requer confirmação no BL2.


## Interspersed Outburst na 1.0.21

A 1.0.20 carregou corretamente no BL2. O consumo ainda dependia de identificar o impacto e completar a sequência nativa. Em rajadas ou tiros sem acerto, esse desenho podia deixar de descontar a carga.

A 1.0.21 debita no POST de FireAmmunition primário. Um disparo completado com carga disponível registra um débito, mesmo se errar. Retiradas as seis inscrições redundantes de SharedFireAmmunition e ExtraFireAmmunition para Outburst. O contador do jogo recebe uma atualização agrupada no PlayerTick existente. A aplicação legítima de status continua recuperando cargas. O disparo também adia a geração passiva de modo que tiros sem acerto não iniciem uma reposição durante o disparo. O observador de dano ainda reinicia esse atraso no acerto tardio reconhecido.

O comparador nativo deixou de ler o estoque e continua exigindo a reserva de impacto. CauseDamage deixa de receber o produto da fórmula pelo estoque e usa a inicialização nativa de uma carga, com escala 3,2 antes do multiplicador de Outburst. Assim o disparo que esvazia o estoque ainda pode causar dano. A etapa nativa de consumo só encerra a reserva e bloqueia o corpo de subtração. O delay nativo anterior ao dano e a guarda do emissor são preservados. A incerteza de atribuição de um projétil leve concorrente afeta o efeito no impacto; o disparo tem débito próprio.

131 testes focados passaram. A simulação de 80 disparos em um tick esgotou 25 cargas com uma publicação e sem estoque negativo. Os testes também cobrem disparo bloqueado, identificadores de projéteis, impacto após o estoque chegar a zero e efeito visual limitado. O log da primeira publicação com débito mostra a contagem anterior, a atual e os disparos descontados. Estabilidade e timing no BL2 aguardam validação da nova versão.


## Balanceamento elemental de Gaige na 1.0.22

Evil Enchantress passa a 5% de choque adicional por rank efetivo. Descrição, fila e aplicação efetiva compartilham o coeficiente. Wires Don't Talk passa a 2% por rank nos canais elementais fora de choque. Os totais de choque direto e eletrocussão são 5% e 10% por rank, respectivamente. Electrical Burn concede 2% de dano de arma por rank por acúmulo, até 10 acúmulos. O máximo no rank 5 continua em 100%, distribuído por mais ativações. A duração compartilhada continua em 8 s. O limite de 10 alimenta o HUD e a apresentação, além da lógica de acúmulos.

89 testes focados passaram. A cobertura confirma o rank efetivo, o dano com escudo, o limite de 10 no HUD, a renovação no limite e as interações com os demais indicadores. A confirmação da aplicação dentro do jogo continua pendente.


## Interspersed Outburst na 1.0.23

O limite de 15 vale para o atributo nativo, a geração por tempo e a recuperação por status. Cada disparo confirmado reinicia a espera de 1,8 s. A partir daí as cargas entram a cada 0,6 s. Impactos tardios não renovam a pausa. Aplicação de status ainda concede uma carga, ou duas para Electrocute, com o mesmo cooldown de 0,5 s. A chance de slag segue 4% por rank efetivo.

CauseDamage usa o inicializador nativo de uma carga com escala 3,2 × 2. A classificação de bosses e campeões foi retirada, assim como a reescrita da fórmula em cada proc. O tiro aplica um modificador temporário MT_PostAdd em InstantHitDamage, calculado como InstantHitDamageBaseValue × 0,10 × rank efetivo. O efeito usa a carga antes do débito e dura apenas a emissão do tiro. O mesmo modificador é reutilizado, com limpeza confirmada no POST incondicional e no reset. O dano de slag continua em uma instância separada e a guarda da partícula continua no fluxo existente.

156 testes focados passaram. Um teste separa a base 100 do dano já modificado 170, obtendo 220 durante um tiro em 5/5 e 170 após o tiro. A suíte também verifica a última carga, a pausa após disparar, o limite e status. A validação no BL2 continua pendente.


## Outburst e Death From Above na 1.0.24

O Amp de Outburst passa para 20% do dano-base da arma por rank efetivo. Em Death From Above, cada rank aumenta em 10% o bônus de Gun Damage de Anarchy. Em 5/5, o dano por acúmulo sobe de 2,5% para 3,75%. Os 93 testes focados passaram, incluindo os valores de descrição, os ranks de mod de classe e a separação entre dano-base e o dano já modificado da arma. Confirmação no BL2 pendente.


## Anarchy na 1.0.25

O coeficiente nativo de dano de arma passa a 2% por acúmulo. Death From Above usa o mesmo coeficiente com seu multiplicador atual de 10% por rank. Em 5/5, cada acúmulo vale 3% de dano de arma. Os 48 testes focados passaram, incluindo o atributo nativo, ranks de mod de classe e as interações existentes de Anarchy. Confirmação no BL2 pendente.

## Legendary Anarchist na 1.0.26

A configuração altera a definição nativa CrossDLCClassModDefinition e valida os atributos originais em Skill1 (Strength of Five Gorillas) e Skill2 (Myelin) antes de gravar. Os novos atributos nativos de rank são Annoyed Android e Death From Above. As outras três habilidades, as tabelas de melhoria e as peças do item mantêm seus valores. O mod de classe é identificado pela definição, inclusive quando vem de um save. Use os slots originais do jogo ao desativar mudanças de outros mods no Legendary Anarchist.

A recarga usa WeaponReloadSpeed com MT_Scale e um inicializador privado. O coeficiente interno negativo é -0,55/80 multiplicado por ClassModItemLevel, que lê ExpLevel do próprio item. O incremento por grade do bônus de recarga é zero. A ficha acompanha os novos atributos e mantém o texto vermelho original. A inicialização tenta configurar o item ao habilitar o mod, ao carregar a árvore da Gaige ou antes de inicializar o Legendary Anarchist. O hook de item sai imediatamente após a configuração e não há consulta periódica.

48 testes focados passaram, incluindo o layout original, a fórmula de recarga, ranks preservados, restauração das tabelas em falha e configurações repetidas. A confirmação do valor mostrado no cartão e da recarga de um Legendary Anarchist equipado continua pendente no BL2.

## Legendary Mechromancer na 1.0.27

A definição nativa do Legendary Mechromancer ativa PrimaryStatBonus02 em AttributeSlotUpgrades. O slot recebe WeaponDamage no mesmo formato de outros COMs lendários com dois bônus. PrimaryStatBonus mantém o atributo ActiveSkillCooldownConsumptionRate e recebe uma curva própria de 35% no nível 80. A curva de WeaponDamage chega a 45% no mesmo nível. Os dois valores usam o nível do item com a mesma rotina de inicialização do Legendary Anarchist. As peças e melhorias de slot existentes são preservadas.

Skill1 troca MorePep pelo atributo de rank ShockStorm, nome interno de Mind Shock. A ficha usa uma apresentação particular com o nome novo. Os outros slots de habilidade seguem a distribuição original. Os dois COMs compartilham o hook PRE já existente de inicialização de itens. Cada definição é configurada de forma independente e o hook sai antes de acessar os argumentos quando ambas estão prontas.

57 testes focados passaram. A ficha, a recarga da façanha e a aplicação dos dois bônus ainda precisam ser conferidas no BL2.

## HUD de Make It Sparkle na 1.0.28

O indicador visual e a testemunha nativa antiga eram temporizados. A renovação da eletrocussão podia chegar entre a última sincronização do ícone e seu vencimento. A rotina passa a manter um único feedback visual sem temporizador próprio. A verificação de status existente controla o fim do ícone quando o último inimigo observado morre, deixa de ser hostil ou perde a eletrocussão. A limpeza também funciona durante pausa e reinicialização.

A aplicação de choque registra o alvo para o próximo tick do jogador. O primeiro estado tenta registrar e ativar o HUD em até dois ticks consecutivos e volta à manutenção existente em caso de vaga indisponível. A leitura do status já feita no cálculo de dano pode registrar um alvo que chegou eletrocutado. A verificação continua limitada aos alvos observados e reaproveita o primeiro testemunho ativo. A vulnerabilidade de 25% segue o status nativo do próprio alvo, e a duração de More Pep segue as regras existentes.

118 testes focados passaram, incluindo choque curto, renovação perto do vencimento, dois alvos, remoção e morte, desativação durante pausa, publicação tardia e compartilhamento de slots com os outros indicadores. A validação do ícone atualizado contra chefe de raid continua pendente no BL2.

## Gaige 1.0.29 — Outburst e eletrocussão de Mind Shock

Outburst usa 10 cargas, intervalo passivo de 0,85 s e Amp de 30% do dano-base da arma por rank. A pausa de 1,8 s após disparo continua valendo. Mind Shock aplica eletrocussão em críticos de arma com 8% por rank, até 100%. A aplicação usa InstantHitDamageBaseValue da arma causadora ou a base anotada na criação de seu projétil. Críticos melee continuam no caminho dos acúmulos de dano crítico. A fila de status usa o tick existente, verifica a imunidade do alvo e reaproveita o status nativo, preservando a integração com More Pep e Make It Sparkle. The Stare deixa de converter aplicações de outros elementos em choque. O ataque de Deathtrap permanece.

133 testes focados passaram, incluindo o limite de cargas, a geração passiva, dano-base versus dano final, crítico por projétil e remoção do efeito antigo. Validação no BL2 pendente.

## Gaige 1.0.30 — chance de status de The Stare

The Stare concede um modificador passivo fixo de 25% para os quatro atributos de chance de status da Gaige. Os efeitos usam o tipo de modificador dos canais correspondentes em More Pep e o alvo nativo Self. A descrição inferior usa a apresentação de chance de choque como referência única para os quatro elementos. A configuração reaproveita a manutenção das habilidades e preserva o ataque nativo de Deathtrap. Os 39 testes focados passaram, incluindo os quatro canais e a repetição da configuração. Validação em combate pendente.

## Gaige 1.0.31 — aplicação de Mind Shock e diagnóstico de Make It Sparkle

A sessão 1.0.29 registrou RuntimeError ao converter UObject para UClass no proc de Mind Shock. A leitura dos metadados do processo confirmou que ApplyStatusEffect.DamageType e WillowDamagePipeline.AdjustDamage.InDamageSource são ClassProperty. O proc pendente guarda por referência fraca o InDamageSource do crítico confirmado. StatusEffectDefinition continua apontando para o choque nativo. Isso restaura o caminho de aplicação ou renovação que alimenta More Pep e Make It Sparkle.

A captura Suporte/probe_gaige_pep_sparkle.py agora registra a eletrocussão ativa, a vida do alvo, o estado lógico de Make It Sparkle e a presença do ícone no slot do HUD. A captura aguarda o primeiro tick válido de gameplay. Os 54 testes focados passaram. A duração visual durante uma raid no motor ainda precisa de confirmação.

## Atributos nativos dos COMs lendários na 1.0

A configuração do Legendary Anarchist e do Legendary Mechromancer altera somente os atributos de rank nos slots solicitados e suas apresentações. A tabela de atributos exibidos no cartão e as curvas nativas permanecem no objeto carregado pelo BL2. O Anarchist recupera o bônus de dano de arma e a penalidade de precisão no próximo início do jogo. O Mechromancer recupera o bônus original de Cooldown Rate. Foram removidos os inicializadores particulares de recarga, cooldown e dano de arma. As peças, identificadores de item e dados de save não são reescritos.

54 testes focados passaram. Eles conferem o bônus e a penalidade nativos, uma ficha sem alteração de atributos, a troca das habilidades e a reconfiguração idempotente. A conferência dos cartões em jogo após reiniciar está pendente.

## Gaige 1.0 — ajustes de 20% Cooler e Outburst

20% Cooler usa 0,4 s por rank efetivo no efeito e no texto, totalizando 2 s em 5/5. O Amp de Outburst passa a 25% por rank efetivo, calculado sobre o dano-base da arma. Os 102 testes focados de críticos, cooldown, Amp, cargas e geração passaram. Validação no jogo pendente.

## Gaige 1.0 — sinal do dano crítico de Discord

O efeito configurado já concedia +40%. A apresentação clonada foi configurada explicitamente com SIGNSTYLE_Positive e sem o remapeamento numérico do modelo. Os 30 testes de Discord, Mind Shock e Anarchy passaram. Eles cobrem a apresentação herdada e o valor positivo no efeito. Validação visual no jogo pendente.

## Gaige 1.0 — Preshrunk Cyberpunk no Legendary Anarchist

O slot que concedia Annoyed Android na versão anterior passa a conceder Preshrunk Cyberpunk. O atributo de rank nativo se chama PreshrunkCyberpunk. A apresentação correspondente é AttrPresent_PreShrunkCyberPunk. A configuração aceita tanto o slot nativo quanto o slot já alterado e retira a apresentação anterior ao entrar novamente. Os 40 testes focados passaram, incluindo a migração dos slots e a ficha. Confirmação em jogo pendente.

## Gaige 1.0 — troca de arma em Annoyed Android

Annoyed Android usa o atributo nativo WeaponSwapTimeMultiplier com o contador de Anarchy e coeficiente de -0,002 na base e no avanço por rank. A atualização de contextos nativa mantém o efeito ligado ao contador. O helper de recarga continua aplicando apenas movimento. Discord remove as linhas de troca de arma da definição principal e da versão ativa, além da apresentação antiga.

47 testes focados passaram, incluindo zero acúmulos, rank efetivo, +50% em 5/5 com 50 acúmulos, reconfiguração e isolamento do bônus de recarga. A confirmação da velocidade de troca em jogo está pendente.
