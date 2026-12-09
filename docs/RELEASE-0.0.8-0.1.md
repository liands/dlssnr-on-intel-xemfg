# DLSS NR on Intel + XeMFG — 0.0.8-0.1

Primeiro lançamento público da integração de Liands para Windows x64.

## Como ler a versão

**0.0.8-0.1** combina duas versões: **0.0.8** é a versão da base DLSS NR on Intel e **0.1** é a primeira versão da integração do painel DLSS NR + XeMFG. O sufixo não é a versão do SDK XeSS/XeMFG nem do OptiScaler. O backend XeMFG deste pacote utiliza o OptiScaler v0.10.6 com as correções locais documentadas.

## O que é possível fazer

- Instalar Neural Rendering (NR), instalar somente XeMFG ou combinar os dois em jogos compatíveis.
- Selecionar o executável na primeira aba e compartilhar automaticamente o jogo e o diretório com a aba XeMFG.
- Instalar e remover NR e XeMFG separadamente, com gerenciamento de estados e backups.
- Configurar ativação e multiplicador do FG, verificar compatibilidade e consultar diagnóstico pela interface.
- Usar a interface em português brasileiro, incluindo controles e mensagens traduzidos.
- Usar os atalhos padrão Home (liga/desliga NR), Insert (painel NR) e End (painel OptiScaler/XeMFG).

## Compatibilidade e requisitos

- Windows x64 e drivers/runtimes compatíveis. A base foi validada localmente com AILA em DX12 na Intel Arc B580; isso não representa suporte universal.
- XeMFG nesta integração requer DirectX 12 e entrada FidelityFX API/FSR 3.1 compatível. DX12 sozinho não garante compatibilidade. As operações FG são bloqueadas fora de DX12.
- NR mantém suas rotas compatíveis de DX12, DX8–11 via DXVK e Vulkan, sujeitas ao jogo e ao driver. Essas rotas não tornam XeMFG disponível em DX11 ou Vulkan.
- Na rota validada: selecione FSR no jogo, deixe o FG nativo do jogo desligado e use janela sem bordas. Não é necessário aparecer uma opção XeSS FG no menu do jogo.
- Os multiplicadores 2×, 3× e 4× dependem do suporte efetivo da GPU/runtime; a B580 foi validada localmente em 3×. Não há promessa de 4× para qualquer GPU.

## Baixar e iniciar

Baixe **DLSS-NR-on-Intel-XeMFG-0.0.8-0.1-Windows-x64.zip**, extraia tudo para uma pasta permanente, gravável e sem acentos no caminho, e execute **INICIAR.cmd**. O ZIP inclui o Python embarcado e os componentes necessários à distribuição; **Code → Download ZIP** e os arquivos automáticos de código-fonte do GitHub não são o pacote executável.

**Nenhuma DLL NVIDIA ou peso de modelo extraído acompanha este release.** Para NR, o usuário deve fornecer sua própria cópia legítima e compatível de `nvngx_dlssnr.dll`; os modelos são extraídos localmente. XeMFG pode ser usado sem NR e sem essa DLL.

Feche o jogo antes de instalar, remover ou salvar configurações FG. Após instalar componentes nos jogos, mantenha a pasta do aplicativo e os backups para permitir restauração.

## Limites desta versão

NR tem custo de processamento e pode reduzir o FPS real. FPS apresentados por FG não equivalem à mesma taxa de simulação ou latência de entrada de FPS reais. Este lançamento não inclui a cópia experimental de otimização de latência e não anuncia redução de input lag comprovada. Consulte README e docs/VALIDACAO.md para os testes realizados e seus limites.

## Créditos e licenças

- [DLSS NR on Intel](https://github.com/Uzbekunknown/dlss-nr-on-intel): uzbekunknown e colaboradores, Apache-2.0; painel NR no jogo por Paimonshen.
- [DLSS Unlocked](https://github.com/ShyVortex/dlss-unlocked): ShyVortex e colaboradores; licença MIT original com copyright de Artur Graniszewski (2024).
- [OptiScaler-NR-PreSR-MFG](https://github.com/ShyVortex/OptiScaler-NR-PreSR-MFG): backend nativo XeMFG, GPL-3.0, com fontes correspondentes e patch fornecidos neste lançamento.
- Integração local do Painel DLSS NR + XeMFG e tradução para português: **Liands**.

Demais atribuições e licenças foram preservadas em THIRD-PARTY-NOTICES.md e nas pastas de licenças. Esta distribuição não é uma versão oficial da NVIDIA, Intel ou AMD.
