# DLSS NR on Intel + XeMFG

Aplicativo Windows que reúne a instalação do **Neural Rendering (NR) para Intel**
e a instalação opcional de **XeMFG**, com interface em português brasileiro.
Integração local do Painel DLSS NR + XeMFG e tradução para português: **LDReviewsGames**. Os projetos originais e seus autores estão identificados nos [créditos](#créditos).

Versão desta distribuição: **0.0.9.5-0.3** — base NR **0.0.9.5** e integração NR + XeMFG **0.3**.
O backend XeMFG utiliza o OptiScaler **v0.10.19 com correções e otimizações**.
É a base principal testada localmente, sem a instrumentação experimental de latência. O NR0.0.9.5 é pré-release no upstream; esta é a combinação validada localmente com a Arc B580.
Mods gráficos continuam sujeitos a incompatibilidades específicas de cada jogo;
esta versão não é uma distribuição oficial da NVIDIA, Intel ou AMD.

## Comparativo visual no AILA

**Jogo de referência:** AILA em **ultrawide**, com **preset ÉPICO** e
**FSR no modo Qualidade**.

Em cada par, a primeira imagem está **com NR** e a segunda **sem NR**.
Clique nas imagens para abrir os arquivos originais em tamanho completo.

### Cena 1 — Quarto

| Com NR | Sem NR |
|---|---|
| [![AILA: quarto com NR, ultrawide, preset ÉPICO e FSR Qualidade](docs/images/aila-quarto-com-nr.jpg)](docs/images/aila-quarto-com-nr.jpg) | [![AILA: quarto sem NR, ultrawide, preset ÉPICO e FSR Qualidade](docs/images/aila-quarto-sem-nr.jpg)](docs/images/aila-quarto-sem-nr.jpg) |

### Cena 2 — Varanda

| Com NR | Sem NR |
|---|---|
| [![AILA: varanda com NR, ultrawide, preset ÉPICO e FSR Qualidade](docs/images/aila-varanda-com-nr.png)](docs/images/aila-varanda-com-nr.png) | [![AILA: varanda sem NR, ultrawide, preset ÉPICO e FSR Qualidade](docs/images/aila-varanda-sem-nr.png)](docs/images/aila-varanda-sem-nr.png) |

## DLL DLSS 5

**Forneça sua própria cópia legítima e compatível de `nvngx_dlssnr.dll`.**

## Baixar e abrir

1. [Neste repositório](https://github.com/liands/dlssnr-on-intel-xemfg), abra **[Releases](https://github.com/liands/dlssnr-on-intel-xemfg/releases/latest) → Assets** e baixe
   **`DLSS-NR-on-Intel-XeMFG-0.0.9.5-0.3-Windows-x64.zip`**.
   O botão verde **Code → Download ZIP** fornece os fontes, sem os binários necessários.
2. Extraia **todo** o pacote para uma pasta permanente e gravável, por exemplo
   `C:\Games\DLSS-NR-XeMFG`. Não execute de dentro do ZIP.
3. Use um caminho **sem acentos ou outros caracteres fora de ASCII**.
   Espaços e o sinal `+` do nome desta pasta são aceitos.
4. Execute **`INICIAR.cmd`**. Também é possível abrir `nr-0.0.9.5/NR-Setup.exe`.
5. O idioma acompanha o Windows quando disponível; selecione **Português** no
   canto superior direito se necessário.

O Python e suas dependências já acompanham o ZIP de uso. Não é necessário
instalar Python, Flask, VS Code, Visual Studio ou ferramentas de compilação para usar.

## Requisitos

- Windows 10/11 de 64 bits, PowerShell do Windows e driver gráfico compatível.
- GPU Intel compatível com o runtime NR. Esta integração foi validada localmente
  em uma **Intel Arc B580**; não é garantia de funcionamento em todas as GPUs.
- Driver Vulkan funcional para o runtime de inferência, inclusive ao usar jogos DX12.
- Bibliotecas Microsoft Visual C++ x64 exigidas pelos componentes nativos. Se
  houver erro de runtime ausente, instale o
  [redistribuível oficial](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist).
- Para **NR**: sua própria cópia compatível de `nvngx_dlssnr.dll`, obtida de forma
  legítima. **Nenhuma DLL NVIDIA ou peso de modelo é incluído ou baixado pelo pacote.**
- Para **XeMFG**: jogo Windows x64 **DirectX 12** com entrada FidelityFX API
  compatível com FSR 3.1. Apenas oferecer DX12 não garante compatibilidade.

Não há detecção universal de todos os sistemas antitrapaça. Use mods em jogos/modos
que os permitam e não utilize NR/FG para contornar proteções de jogos online.

## Escolher o jogo

Na aba **Instalação**, selecione o jogo em **Meus jogos** ou use **Escolher o .exe**.
Selecione o executável responsável pela renderização, que pode estar em uma
subpasta do jogo, e confira sua API gráfica. A aba XeMFG acompanha automaticamente
esse executável e diretório; não é necessário selecionar o jogo duas vezes.

O pacote começa sem jogo selecionado, sem perfil pessoal, sem instalação já marcada
como concluída e sem dados de biblioteca de outro computador.

## Instalar somente NR

1. Escolha o jogo e a API na aba **Instalação**.
2. Em **Sua DLL da NVIDIA**, selecione sua `nvngx_dlssnr.dll`.
3. Mantenha o Python embarcado selecionado e execute **Verificar**.
4. Com o jogo fechado, clique em **Instalar NR**. Os modelos são extraídos
   localmente da DLL fornecida por você.
5. Inicie o jogo. Em DX12, habilite o upscaler que o instalador indicar
   (XeSS, FSR 3.1 ou a rota OptiScaler detectada).
6. Use **Home** para ativar/desativar o NR e **Insert** para o painel NR.

O preset B exige uma DLL compatível que contenha esse modelo, como a geração
310.9.16. Se a extração falhar, consulte os detalhes da verificação. O pacote não
inclui o preset B previamente extraído de outra instalação.

O NR **adiciona processamento** e pode reduzir o FPS real. Não é um gerador de
quadros. Compare a mesma cena com o efeito ligado e desligado para avaliar o custo
e a imagem. Os controles NR ajustam escala, intensidade e outros parâmetros.

## Instalar somente XeMFG

1. Selecione o jogo na aba **Instalação** e confirme **DirectX 12**.
2. Abra **XeMFG** e clique em **Verificar compatibilidade**.
3. Escolha ativação e multiplicador e clique em **Instalar XeMFG**, com o jogo fechado.
4. Na rota validada, selecione **FSR** como entrada no jogo, deixe o **FG nativo
   do jogo desligado** e use **janela sem bordas**.
5. **End** abre o painel OptiScaler/XeMFG. O menu do jogo pode continuar mostrando
   apenas FSR/DLSS; não é necessário aparecer uma opção chamada XeSS FG nele.

XeMFG pode ser instalado **sem NR**, sem DLL NVIDIA e sem modelos NR. A instalação
NR fica disponível separadamente caso você queira combinar os dois depois.

| Modo solicitado | Quadros interpolados por quadro real |
|---|---:|
| 2× | 1 |
| 3× | 2 |
| 4× | 3 |

O teto efetivo depende da GPU/runtime e pode ser menor que o solicitado. A B580
foi validada localmente em 3×; 4× não é apresentado como validado em partida longa.
FPS apresentado com FG não representa a mesma taxa de atualização da simulação ou
a mesma resposta de entrada de FPS reais equivalentes.

## Painel End: português, XeMFG e FSR

O painel no jogo possui seletor **English / Português**, independente do idioma
da janela do instalador. Escolha o idioma e use **Salvar configurações** no
rodapé do próprio painel para persistir a escolha.

A edição Intel Arc oferece **XeFG/XeMFG como principal**, **FSR 3.1 FG (2×)** como
alternativa e desligado. Para trocar o motor, selecione **Motor de FG (reiniciar)**,
salve e reinicie o jogo. Os blocos exclusivos de RTX/Smooth Motion ficam ocultos;
entradas DLSSG/Streamline/NVNGX necessárias à compatibilidade são preservadas.
FSR FG é uma alternativa de saída; a entrada FSR 3.1 usada pelo instalador continua
sendo uma exigência separada de compatibilidade do jogo.

Com XeMFG e Source=OptiScaler, a v0.10.19 também oferece:

- **MFG dinâmico**: escolhe a quantidade de quadros para alcançar o FPS alvo,
  respeitando o teto escolhido e a capacidade alocada pela GPU/runtime. Alvo 0
  usa a taxa de atualização da tela. Desligado por padrão.
- **Forçar recomposição da interface**: usa uma imagem sem HUD quando o HUDFix
  consegue capturá-la. Depende do jogo e pode reduzir cintilação; não garante sua
  eliminação. Desligado por padrão e sujeito aos bloqueios de compatibilidade.
- **Off no slider do multiplicador**: pausa o FG na sessão atual, preservando a
  quantidade salva. É diferente de desligar o motor no seletor e salvar/reiniciar.

O aviso inicial **DLSS Unlocked** foi mantido. A implementação e os créditos dos
projetos originais continuam identificados abaixo e nas licenças.

## Usar os dois e remover separadamente

Você pode instalar NR primeiro e XeMFG depois, ou fazer o inverso. Os componentes
são independentes: **Remover NR** preserva FG; **Remover XeMFG** preserva NR existente.
A integração pode adaptar o encadeamento dos proxies NR quando FG é adicionado ou
removido; use os botões da aplicação para manter seus manifestos consistentes.

| Atalho padrão | Função |
|---|---|
| Home | Ativar/desativar NR |
| Insert | Painel NR |
| End | Painel OptiScaler/XeMFG |

Os atalhos NR dependem de NR instalado e podem variar se forem reconfigurados.
Feche o jogo antes de instalar, remover componentes ou salvar opções FG.

## Compatibilidade das APIs

| API do jogo | NR | XeMFG desta integração |
|---|---|---|
| DX12 | Conforme entrada XeSS/FSR/OptiScaler e verificações | Requer entrada compatível e validação |
| DX8–11 via DXVK | Rota do NR, sujeita ao jogo/driver | Indisponível |
| Vulkan | Rota do NR, sujeita ao jogo/driver | Indisponível |
| OpenGL | Sem rota de instalação NR neste pacote | Indisponível |

A aba XeMFG continua acessível fora de DX12 para mostrar o aviso, com operações
FG bloqueadas. Isso não impede o uso separado do NR nas suas rotas compatíveis.

## Pasta permanente, backups e atualização

**Não mova nem exclua a pasta depois de instalar NR/FG em jogos.** Os arquivos
instalados podem referenciar este runtime e os backups ficam nesta pasta.

- `backups/`: originais necessários à recuperação; criada conforme o uso.
- `components/` e `integrations/`: propriedade e estado por jogo; criadas conforme o uso.
- `nr-0.0.9.5/work/windows-profile.json`: jogo selecionado e caminhos locais.
- `nr-0.0.9.5/work/nr_settings.json`: preferências NR.
- `nr-0.0.9.5/work/mlxw/`: pesos extraídos **no computador do usuário**.
- Logs e caches são gerados durante o uso; não fazem parte dos modelos publicados.

Para mudar de pasta/versão, remova os componentes dos jogos pela aplicação antiga,
preserve seus backups enquanto houver instalações pendentes e só então configure
a nova pasta. Não substitua DLLs manualmente para contornar as verificações de hash.

A consulta de atualizações da janela refere-se ao projeto NR original, não a esta
integração de LDReviewsGames. Ela vem desativada na primeira abertura deste pacote.
Para atualizar a integração, acompanhe os lançamentos deste repositório.

## Problemas comuns

| Sintoma | Verificação |
|---|---|
| Pacote incompleto ao abrir | Baixe o ZIP executável em Releases, extraia tudo e mantenha a estrutura |
| Erro de caminho ASCII | Extraia para uma pasta sem acentos, antes de instalar em qualquer jogo |
| Modelos ausentes ou extração falhou | Selecione sua própria DLL compatível e consulte Detalhes da verificação |
| XeMFG bloqueado | Confirme DX12, executável correto e entrada compatível; DX12 sozinho não basta |
| Não aparece XeSS FG no menu do jogo | Use a aba/painel XeMFG; a entrada do jogo continua sendo FSR na rota validada |
| Menos FPS com NR | O custo de inferência é esperado; compare a mesma cena com Home ligado/desligado |
| Jogo sem NR após instalação | Confira API/upscaler, privilégios do jogo/launcher e detalhes da verificação |
| DLL modificada/backup inválido | Preserve os arquivos e backups; não force restauração nem misture instaladores |

O **Diagnóstico FG** pode mostrar um registro histórico com o jogo fechado.
Isso confirma um resultado anterior, não geração acontecendo naquele momento.
Ao relatar problemas, informe GPU, driver, Windows, jogo, API e opções usadas.
Revise relatórios/logs antes de publicá-los: arquivos gerados no uso podem conter
seus caminhos locais e a lista de jogos.

## Estrutura e desenvolvimento

```text
INICIAR.cmd                Entrada recomendada
README.md                  Este guia
project.json               Caminhos relativos do pacote
unified_setup.py            Integrador de instalação/recuperação
nr-0.0.9.5/                  Interface, Python, runtime NR e extratores
dlss-unlocked/              Payload FG, bibliotecas e licenças
overrides/                 DLL OptiScaler corrigida e hash esperado
sources/                   Fontes correspondentes, patch e procedência
licenses/                  Licenças adicionais e avisos
tools/                     Integridade e empacotamento para mantenedores
docs/PUBLICACAO.md          Como publicar repositório e Release
```

Interface: WPF/XAML em `nr-0.0.9.5/windows-wizard.ps1`, hospedada por PowerShell.
Backend: módulos Python em `nr-0.0.9.5/scripts/` e `unified_setup.py`.
Inferência: Python + bibliotecas nativas + shaders SPIR-V; não utiliza Flask.
A instalação funciona a partir de caminhos relativos ao pacote, sem depender do
diretório E: do autor. Após configurar um jogo, seu perfil contém caminhos absolutos
próprios, motivo para manter a pasta permanente.

Veja [fontes e compilação](sources/SOURCES.md), [licenças](THIRD-PARTY-NOTICES.md)
e [publicação no GitHub](docs/PUBLICACAO.md).

## Créditos

- **Projeto original NR:** [DLSS NR on Intel](https://github.com/Uzbekunknown/dlss-nr-on-intel), de **uzbekunknown e colaboradores**, Apache-2.0. Fornece o runtime, a inferência Intel e a interface de base.
- **Base usada na integração XeMFG:** [DLSS Unlocked](https://github.com/ShyVortex/dlss-unlocked), mantido por **ShyVortex e colaboradores**. Seus componentes mantêm suas licenças; o LICENSE do projeto registra MIT e copyright de **Artur Graniszewski (2024)**.
- Painel NR no jogo: **Paimonshen**.
- Integração local do Painel DLSS NR + XeMFG e tradução para português: **LDReviewsGames**. Os projetos originais e seus autores estão identificados nos [créditos](#créditos).
- **Backend nativo XeMFG:** [OptiScaler-NR-PreSR-MFG](https://github.com/ShyVortex/OptiScaler-NR-PreSR-MFG), de **ShyVortex e demais autores/colaboradores do OptiScaler**, **GPL-3.0**. A DLL fornecida deriva deste fork e inclui as correções documentadas em `sources/SOURCES.md`.
- MLX-DLSS: **iamwavecut e colaboradores**, Apache-2.0.
- DXVK: **Philip Rebohle e colaboradores**, zlib.
- Dear ImGui: **Omar Cornut e colaboradores**, MIT.
- Demais autores, termos e avisos originais permanecem nos componentes e licenças.

DLSS e suas marcas/arquivos pertencem à NVIDIA; XeSS/XeMFG, à Intel; FSR, à AMD.
As licenças dos componentes são distintas; o arquivo LICENSE não substitui os
termos próprios dos binários/SDKs redistribuídos.

Repositório desta integração: [https://github.com/liands/dlssnr-on-intel-xemfg](https://github.com/liands/dlssnr-on-intel-xemfg).

## Novidades da integração0.3

- NR0.0.9.5, OpenCL otimizado e controles novos traduzidos: processamento dentro do jogo e NR assíncrono opcionais, desligados por padrão.
- OptiScaler0.10.19 operacional com correções XeLL/Streamline, interface Intel Arc EN/PT e crédito LDReviewsGames.
- XeSS FG DX11 por captura com Magpie incluído no mesmo pacote. Aceita captura de jogos x86/x64 em janela/sem bordas, sem exigir upscaler do jogo; não injeta DLL no jogo.
- Modos de cadência automático, base personalizada e sem limite automático; opções de apresentação, mouse3D e profiler. Magpie e XeMFG DX12 não devem funcionar simultaneamente.
- End abre o painel do XeMFG DX12 ou o profiler do Magpie quando a respectiva rota está ativa.
- XeMFG DX12 usa uma entrada temporal compatível; a instalação automatizada atual exige a API FidelityFX/FSR3.1, além de DX12/x64 e verificações de compatibilidade.
- Configuração e remoção devem ser feitas pela cópia do aplicativo que instalou o componente. Não sobrescreva DLLs desconhecidas nem copie estados de outras instalações.

Para começar: selecione o jogo na aba Instalação, forneça sua DLL NVIDIA para NR e instale NR se desejar. Na aba XeMFG, escolha a rota DX12 ou XeSS FG DX11. FG é independente do NR. Nenhuma opção gera frames se sua rota não estiver efetivamente ativa; o contador do NR não representa sozinho os quadros apresentados pelo FG externo.
