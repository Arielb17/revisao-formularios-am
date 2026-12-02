$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$requirementsPath = Join-Path $projectRoot 'requirements.txt'
$pythonPath = Join-Path $projectRoot '.venv312\Scripts\python.exe'

if (-not (Test-Path $pythonPath)) {
    throw "Não encontrei o interpretador em '$pythonPath'. Confira se este script está na raiz do projeto e se a pasta .venv312 existe."
}

if (-not (Test-Path $requirementsPath)) {
    @(
        'numpy==2.3.5'
        'pandas==2.2.3'
        'matplotlib==3.10.8'
        'scikit-learn==1.8.0'
        'huggingface_hub>=0.34,<2'
    ) | Set-Content -Path $requirementsPath -Encoding utf8
    Write-Host 'Criei requirements.txt na raiz do projeto.'
} else {
    Write-Host 'requirements.txt já existe; vou usá-lo sem substituir o conteúdo.'
}

$pythonVersion = & $pythonPath -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
if ($LASTEXITCODE -ne 0) {
    throw 'Não consegui executar o Python da .venv312.'
}
if ($pythonVersion.Trim() -ne '3.12') {
    throw "A .venv312 está usando Python $($pythonVersion.Trim()); o projeto foi preparado para Python 3.12."
}

Write-Host 'Instalando dependências na .venv312...'
& $pythonPath -m pip install -r $requirementsPath
if ($LASTEXITCODE -ne 0) {
    throw 'A instalação falhou. O requirements.txt foi mantido para nova tentativa.'
}

Write-Host 'Ambiente configurado com sucesso.'
