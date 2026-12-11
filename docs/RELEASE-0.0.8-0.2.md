# DLSS NR on Intel + XeMFG 0.0.8-0.2

**0.0.8** identifica a base do NR on Intel; **0.2** identifica a revisão da
integração do painel NR + XeMFG. Esta atualização preserva a Release 0.0.8-0.1.

## O que mudou

- OptiScaler atualizado para **v0.10.10**, preservando as correções Intel Arc B580.
- Painel End com seletor **English / Português**, tradução completa e persistência.
- Interface FG Intel Arc: **XeFG/XeMFG principal**, **FSR 3.1 FG 2×** alternativo;
  opções exclusivas de RTX/Smooth Motion ocultas, protocolos de entrada preservados.
- MFG dinâmico por FPS alvo, recomposição da interface e pausa do FG pelo slider.
  Os dois recursos opcionais continuam desligados por padrão e dependem do jogo.
- Runtime AMD FidelityFX e licença incluídos, com controle de propriedade por jogo
  e reconhecimento de instalações antigas com quatro bibliotecas.
- NR continua independente: instale somente NR, somente FG ou os dois; seleção
  do executável compartilhada, configuração e remoção separadas no mesmo programa.

## Download e uso

Baixe **DLSS-NR-on-Intel-XeMFG-0.0.8-0.2-Windows-x64.zip**, extraia tudo para uma
pasta permanente/grável e sem acentos e execute **INICIAR.cmd**. Python embarcado
incluído. Code / Download ZIP e os arquivos de fonte automáticos não substituem
o ZIP executável. O checksum SHA256 e os fontes correspondentes acompanham a Release.

**Nenhuma DLL NVIDIA ou peso extraído está incluído.** Para NR, forneça sua própria
cópia legítima e compatível de `nvngx_dlssnr.dll`; a extração é local. XeMFG funciona
independentemente de NR e dessa DLL. O aviso inicial DLSS Unlocked foi mantido.

## Compatibilidade e validação

Windows x64, Intel Arc compatível com NR e driver/runtime apropriados. O instalador
FG continua exigindo **DX12 + entrada FidelityFX API/FSR 3.1 compatível**; DX12
sozinho não basta. A DLL não contém restrição ao nome do AILA. Esse jogo e a B580
foram a referência real de teste, com funcionamento normal confirmado pelo usuário.
Isso não representa compatibilidade universal, validação de todos os multiplicadores,
das opções novas ou ganho comprovado de FPS/latência. NR tem custo de processamento.

Na rota validada, use FSR no jogo, FG nativo desligado e janela sem bordas.
**Home:** NR ligado/desligado. **Insert:** painel NR. **End:** painel FG.
Feche o jogo para instalar/remover/configurar componentes. Preserve pasta e backups.
Quem já instalou componentes com outra cópia deve removê-los pela aplicação antiga
antes de migrar de pasta; não substitua DLLs manualmente em instalações gerenciadas.

## Créditos e licenças

- [DLSS NR on Intel](https://github.com/Uzbekunknown/dlss-nr-on-intel): uzbekunknown
  e colaboradores, Apache-2.0; painel NR por Paimonshen.
- [DLSS Unlocked](https://github.com/ShyVortex/dlss-unlocked): ShyVortex e
  colaboradores; MIT original de Artur Graniszewski (2024).
- [OptiScaler-NR-PreSR-MFG](https://github.com/ShyVortex/OptiScaler-NR-PreSR-MFG):
  backend GPL-3.0; fontes correspondentes e patch local fornecidos nesta Release.
- Integração local do Painel DLSS NR + XeMFG e tradução para português: **Liands**.

Demais créditos e licenças preservados em THIRD-PARTY-NOTICES.md e nos componentes.
Esta integração não é uma versão oficial da NVIDIA, Intel ou AMD.
