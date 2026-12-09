# Verificações desta distribuição

Preparação em 09/12/2026, a partir da base principal NR 0.0.8 + OptiScaler corrigido.

- 54 testes Python passaram: 48 regressões do integrador/componentes e seis testes de distribuição.
- As regressões simulam instalação, remoção independente e recuperação em arquivos temporários.
- Primeira execução sem perfil/jogo/modelos e resolução de caminhos relativos foram verificadas.
- Um teste de realocação usa outra pasta temporária com espaços e sinal +, sem depender do diretório do autor.
- Interface WPF carregada: 131 controles nomeados e 276 chaves nos cinco idiomas EN/PT/ZH/RU/ES.
- Prévia WPF renderizada e inspecionada; o caminho usado na demonstração é fictício.
- DLL OptiScaler idêntica à baseline principal por SHA256; a instrumentação de latência não foi incluída.
- Foram verificados shaders exigidos, quatro DLLs companheiras FG, licenças e fontes correspondentes.
- Os fontes exportados cobrem os arquivos de compilação/include disponíveis referenciados pelo projeto nativo.
- A árvore pública e os textos do arquivo de fontes foram examinados para caminhos locais da instalação do autor.
- Não há DLL NVIDIA de modelos, pesos extraídos, perfil pessoal, inventário de jogos ou backups de instalações.
- O .gitignore foi verificado para impedir rastreamento dos arquivos acima de 100 MiB presentes no pacote.
- O ZIP final possui checksum SHA256; seus arquivos são conferidos também pelo manifesto SHA256SUMS.txt.

## Limites

Não foi instalada esta cópia em outro computador, nem feita nova instalação em jogo real nesta etapa.
A validação anterior do AILA/B580 pertence à base de execução usada, não a uma campanha universal de testes.
NR continua exigindo a DLL compatível fornecida pelo usuário e extração local dos modelos.
Não se afirma ganho de FPS real por NR, redução de input lag, compatibilidade universal ou estabilidade garantida.
A cópia de otimização XeMFG e seus diagnósticos ficaram fora deste lançamento.

Os logs detalhados da preparação ficam no ambiente de desenvolvimento do mantenedor, fora do pacote público,
pois podem conter caminhos do computador utilizado nos testes.