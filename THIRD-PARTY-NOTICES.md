# Licenças e atribuições

Preserve os arquivos LICENSE/NOTICE originais e as licenças dentro dos componentes.
Este documento organiza as atribuições; não substitui seus termos.

| Componente | Termos e arquivo |
|---|---|
| NR on Intel e sua interface | Apache-2.0; LICENSE, nr-0.0.9.5/LICENSE e NOTICE |
| DLSS Unlocked (ShyVortex e colaboradores; copyright MIT original: Artur Graniszewski) | Projeto base/referência de integração; licenses/DLSS-Unlocked-MIT.txt; componentes têm termos próprios |
| OptiScaler/fork XeMFG | GPL-3.0; licenses/OptiScaler-GPL-3.0.txt e fontes em sources/ |
| MLX-DLSS | Apache-2.0; nr-0.0.9.5/work/mlx-dlss/LICENSE |
| Python | PSF; nr-0.0.9.5/python/LICENSE.txt |
| NumPy/safetensors e dependências | Licenças nos respectivos diretórios *.dist-info do Python |
| DXVK | zlib; nr-0.0.9.5/dxvk/LICENSE e arquivos originais |
| Dear ImGui/FidelityFX e contribuições NR | Arquivos em nr-0.0.9.5/licenses/ |
| AMD FidelityFX FSR 3.1 FG (runtime DX12) | MIT; dlss-unlocked/Licenses/FidelityFX-SDK-LICENSE.txt |
| Intel XeSS/XeSS-FG/XeLL | Termos próprios em dlss-unlocked/Licenses/Intel_XeSS_LICENSE.txt e XeSS_LICENSE.txt |
| Microsoft DirectX/D3D12Core | dlss-unlocked/Licenses/DirectX_LICENSE.txt |

Os binários Intel e Microsoft foram copiados sem alteração de arquivo. Seus
termos próprios continuam aplicáveis ao uso, à operação e à redistribuição.
O OptiScaler utilizado contém o mecanismo XeMFG do fork e as correções locais
descritas em sources/SOURCES.md; não é uma versão oficial da Intel.

O NOTICE original do NR descreve o repositório upstream. Este pacote acrescenta
runtime Python/DXVK e componentes FG com suas licenças preservadas. Não inclui
nvngx_dlssnr.dll, outras DLLs NVIDIA de modelos DLSS ou pesos extraídos.

Implementação XeMFG e tradução para português: LDReviewsGames. Os créditos anteriores
não foram removidos. Não se atribui a LDReviewsGames a autoria dos projetos de terceiros.

## Projetos originais

- DLSS NR on Intel: https://github.com/Uzbekunknown/dlss-nr-on-intel
- DLSS Unlocked: https://github.com/ShyVortex/dlss-unlocked
- Fork OptiScaler com XeMFG: https://github.com/ShyVortex/OptiScaler-NR-PreSR-MFG

LDReviewsGames é creditado pela integração local, distribuição e tradução. O runtime NR, a rede, o OptiScaler, o desbloqueador e os SDKs não são apresentados como criações de LDReviewsGames.

Magpie fork SAOG0721/Magpie: GPL-3.0, licenses/Magpie-GPL-3.0.txt e sources/Magpie-v0.7.1-source.zip. Adaptador XeLL local e controlador: fontes incluídos, licenças dos projetos preservadas. Intel XeSS-FG/XeLL originais mantêm seus termos.
