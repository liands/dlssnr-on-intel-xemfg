# Fontes correspondentes

NR0.0.9.5: https://github.com/Uzbekunknown/dlss-nr-on-intel commit0d44f576f44c9110de5becf35ac93706c4bee9e5. Fontes nativos/Python disponíveis em nr-0.0.9.5/src e scripts; dependências upstream necessárias para recompilar NR.

OptiScaler: https://github.com/ShyVortex/OptiScaler-NR-PreSR-MFG tagv0.10.19, commit6355cda724e04d88fba7b977e6b30d5b3c49e38a. ZIP de fontes completos e dependências locais, patch da edição Arc/EN/PT. Build Release/x64 MSVCv145, PreBuildEventUseInBuild=false e PostBuildEventUseInBuild=false. Nenhum diagnóstico da pesquisa foi promovido. DLLs NVIDIA opcionais não acompanham os fontes/pacote.

Magpie: https://github.com/SAOG0721/Magpie commit aa2739497b636205e7004cae1c9b32bb26da5ab9, binário upstream não recompilado; ZIP de fontes versionados incluído. Adaptador XeLL original local em xell-adapter/, compilar em Developer Command Prompt x64, preservar vendor libxell_intel.dll. Controladores/integração modificados em scripts/.

Cabeçalhos e dependências podem conter referências aos fornecedores NVIDIA/AMD/Intel; isso não inclui os runtimes NVIDIA proibidos para esta distribuição. Não se promete build byte-idêntico com toolchains diferentes.
