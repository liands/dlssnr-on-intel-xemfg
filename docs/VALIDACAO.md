# Verificações desta distribuição

Atualização 0.0.8-0.2 em 11/12/2026, NR 0.0.8 + OptiScaler v0.10.10.

A base privada equivalente foi compilada em Release/x64 com MSVC v145. Passaram
56 suítes C++ e 84 testes Python do integrador/atualizador. Foram conferidas 938
exportações, imports, 1.177 traduções UTF-8 e os fontes correspondentes ao binário.
Os runtimes Intel existentes permaneceram iguais; FSR 3.1 FG inclui runtime AMD
e licença MIT. A DLL pública é idêntica ao build validado por SHA256.

O usuário confirmou funcionamento normal no AILA DX12 / Intel Arc B580, incluindo
NR + XeMFG e painel Português na v0.10.10. Isso valida a base nesse cenário, sem
certificar qualquer jogo, GPU ou multiplicador. Os recursos opcionais MFG dinâmico,
recomposição da HUD e pausa em sessão não tiveram certificação individual em jogo.
Não houve novo benchmark de FPS/latência nem promessa de redução de input lag.

As verificações específicas da árvore pública incluem caminhos relativos,
realocação para diretório com espaços e +, estado inicial sem jogo selecionado,
instalação/configuração/restauração de FG com a DLL real em jogo fictício, integridade
do pacote e ausência de DLL NVIDIA, pesos, perfis e estados pessoais. O relatório
final desta preparação fica em docs/PACKAGE-VALIDATION.json.

O pacote executável inclui Python e dependências; Code / Download ZIP fornece os
fontes e não é o pacote de uso. NR exige DLL compatível fornecida pelo usuário e
extração local. Testes não extraíram modelos nem incluíram pesos ou DLL NVIDIA.
Logs internos completos ficam fora da distribuição; podem conter caminhos locais.
