# Publicar no GitHub

Repositório desta distribuição: https://github.com/liands/dlssnr-on-intel-xemfg.
Tag do lançamento inicial: `v0.0.8-xemfg.1`.

## Repositório

Use esta pasta como raiz do repositório da distribuição. O `.gitignore` mantém DLLs, Python
binário, arquivos ZIP, modelos, perfis, logs, inventários de jogos e backups fora
do histórico. Não use `git add -f` para contornar essa proteção.
O repositório reúne a documentação e os fontes Python/PowerShell; o pacote pronto
para executar deve ser publicado como **asset de Release**, junto aos fontes nativos.

GitHub bloqueia arquivos acima de 100 MiB no Git comum e limita uploads de arquivo
pelo navegador a 25 MiB. Consulte a
[documentação oficial](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).

## Assets do lançamento

1. Publique `dist/DLSS-NR-on-Intel-XeMFG-Windows-x64.zip`.
2. Publique o arquivo SHA256 correspondente, também em `dist/`.
3. Disponibilize `sources/OptiScaler-v0.10.6-corresponding-source.zip` e o patch
   no mesmo lançamento; os fontes também acompanham o ZIP completo.
4. Na descrição, indique NR 0.0.8, revisão de integração 2026.12.09, Windows x64,
   requisitos e necessidade de DLL NVIDIA própria para NR. Não anuncie suporte
   universal, ganho de FPS real pelo NR ou otimização de input lag já comprovada.

O README já aponta para o repositório e para sua página de Releases.
Os botões de repositório/atualização da aplicação ainda apontam ao NR upstream;
o README esclarece essa diferença e a consulta automática vem desativada.

## Atualizar os assets

Em uma árvore limpa, antes de configurar jogos nela:

```powershell
& '.\nr-0.0.8\python\python.exe' -B '.\tools\build_release.py'
```

O empacotador recusa DLLs NVIDIA de modelos, pesos extraídos, perfis e estados de
jogos. Não remova essas proteções para publicar sua instalação pessoal.
Guarde a árvore de publicação separada da instalação que você usa em jogos.

## Procedência

Leia `sources/SOURCES.md` e `THIRD-PARTY-NOTICES.md`. O pacote não inclui os testes
experimentais de latência. Os fontes correspondentes do OptiScaler preservam as
correções locais presentes na DLL baseline; não são o código da cópia Otimizacao.
O arquivo `docs/VALIDACAO.md` descreve as verificações e seus limites.
