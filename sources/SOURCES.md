# Fontes e procedência

## NR 0.0.8
Origem: https://github.com/Uzbekunknown/dlss-nr-on-intel
Commit informado pela distribuição: `192fdfabf6a669fb3bfe489c2aef39e1e74399be`.
Os módulos Python em uso estão em `nr-0.0.8/scripts/` e `nr-0.0.8/src/`.
O arquivo `NR-0.0.8-native-source-snapshot.zip` preserva os fontes nativos disponíveis
no pacote de trabalho; não é apresentado como um checkout completo de build do NR.
Para reconstruir todos os binários NR, use o checkout upstream do commit indicado,
seu CMake/scripts de build e suas dependências. As DLLs/shaders NR desta distribuição
são os mesmos da base local 0.0.8; não incluem as experiências de otimização.

## OptiScaler utilizado para XeMFG
Origem: https://github.com/ShyVortex/OptiScaler-NR-PreSR-MFG
Tag `v0.10.6`, commit `b3c3bcad3cd4b22db2020ec0ecdd0493b86f94b6`, GPL-3.0.
`OptiScaler-v0.10.6-corresponding-source.zip` inclui os arquivos versionados do
checkout usado, as dependências dos submódulos fixados e as quatro alterações
locais de C++ já aplicadas. Não contém histórico Git, credenciais ou diretórios de build.
`OptiScaler-local-fixes.patch` permite revisar as diferenças sobre a base original.
`submodules.txt` registra as revisões das dependências.

Correções locais: validação da alocação e teto nativo na B580, preservação do FG
controlado pelo OptiScaler quando o jogo desliga DLSS-G, e envio de exposição
XeSS apenas quando o contexto foi criado com a flag correspondente.

Compilação utilizada: MSVC 14.52.37025 x64, toolset v145, Windows SDK instalado.
Para reconstruir, extraia o arquivo de fontes, abra OptiScaler.sln e configure
Release/x64 com o toolset disponível. Na compilação original foi usado v145 e
`PostBuildEventUseInBuild=false`; comandos equivalentes em um Developer PowerShell:

```powershell
MSBuild.exe .\OptiScaler.sln /m:4 /p:Configuration=Release /p:Platform=x64 /p:PlatformToolset=v145 /p:PostBuildEventUseInBuild=false
```

As ferramentas/SDKs e bibliotecas de terceiros mantêm suas licenças próprias.
Não se promete reprodução byte a byte com compiladores, datas ou SDKs diferentes.
O hash da DLL fornecida está em `../overrides/native-build.json`.
Ao redistribuir a DLL OptiScaler, disponibilize seus fontes correspondentes e
licença no mesmo lançamento; não publique apenas a DLL desacompanhada dos fontes.

## DLSS Unlocked

O pacote/projeto [DLSS Unlocked](https://github.com/ShyVortex/dlss-unlocked), mantido por ShyVortex e colaboradores, foi a base de referência da integração XeMFG. A DLL nativa efetivamente utilizada é o fork OptiScaler identificado acima; a licença MIT do projeto DLSS Unlocked não substitui a GPL dessa DLL nem as licenças dos SDKs. O LICENSE MIT original do DLSS Unlocked foi preservado em `../licenses/DLSS-Unlocked-MIT.txt`.
