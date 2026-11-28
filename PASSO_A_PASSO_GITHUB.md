# Passo a Passo — Publicar o Global Observatory on Additives in Tobacco and Nicotine Products no GitHub Pages

Esta pasta (`github_deploy`) já está pronta e limpa para ir diretamente para o **GitHub** (contém apenas o site estático `web/`, os agentes multilíngues `agents/`, o `.gitignore`, `requirements.txt` e o workflow automático `.github/workflows/update_radar.yml`, **sem** PDFs nem arquivos `.docx`).

---

## Pré-requisitos
* Uma conta gratuita no [GitHub](https://github.com).
* [Git](https://git-scm.com/downloads) instalado no Windows (ou use o **Método B** abaixo sem linha de comando).

---

## Método A — Passo a Passo Recomendado (via PowerShell / Git)

### 1. Criar o repositório no GitHub
1. Acesse **[github.com/new](https://github.com/new)**.
2. Em **Repository name**, escolha um nome sem espaços (ele fará parte do endereço do site), por exemplo:
   `tobacco-additives-observatory`
3. Deixe marcado como **Public** *(necessário para hospedagem gratuita no GitHub Pages)*.
4. **Não** marque *Add a README file* nem *.gitignore* (os arquivos já estão aqui dentro).
5. Clique em **Create repository**.

### 2. Enviar os arquivos desta pasta para o GitHub
Abra o **PowerShell** e execute os comandos abaixo dentro da pasta `github_deploy` (substituindo `SEU_USUARIO` e `SEU_REPOSITORIO`):

```powershell
cd "d:\OneDrive - ANVISA - Agencia Nacional de Vigilancia Sanitaria\teste IA\Python\Mapa Aditivos\github_deploy"

git init
git branch -M main
git add .
git commit -m "Initial release: Global Observatory on Additives in Tobacco and Nicotine Products"
git remote add origin https://github.com/SEU_USUARIO/SEU_REPOSITORIO.git
git push -u origin main
```

> **Nota sobre login no Windows:** ao rodar `git push`, o Git Credential Manager abrirá uma janela do navegador para você autorizar sua conta do GitHub com 1 clique.

### 3. Configurar o GitHub Pages e Permissões de Automação
1. No seu repositório no GitHub, clique em **Settings** (aba superior direita).
2. No menu lateral esquerdo, clique em **Pages**.
3. Em **Build and deployment → Source**, selecione **GitHub Actions** *(não escolha "Deploy from a branch", porque o workflow já publica a pasta `web/` diretamente)*.
4. Ainda em **Settings**, no menu lateral esquerdo clique em **Actions → General**.
5. Role até **Workflow permissions**, selecione **Read and write permissions** e clique em **Save** *(necessário para que o robô semanal consiga salvar as notícias atualizadas de volta no repositório)*.

### 4. (Opcional) Chave Gemini para o Radar
* O Radar Regulatório de 20 idiomas **já funciona gratuitamente sem chave de API**.
* Caso deseje tradução/extração via IA Gemini: vá em **Settings → Secrets and variables → Actions → New repository secret**, crie `GEMINI_API_KEY` com sua chave do [Google AI Studio](https://aistudio.google.com/).

### 5. Publicar e abrir o link online
1. Clique na aba **Actions** no topo do repositório.
2. No menu esquerdo, clique em **Weekly 20-Language Tobacco Additives Radar & Deploy**.
3. Clique em **Run workflow → Run workflow**.
4. Aguarde ~1 a 2 minutos até aparecer o ícone verde ✅.
5. Ao abrir a execução concluída (etapa **Deploy to GitHub Pages**), aparecerá a URL pública do seu site:
   `https://SEU_USUARIO.github.io/SEU_REPOSITORIO/`

A partir desse momento, **toda segunda-feira às 06:00 UTC** o GitHub executará automaticamente os 20 agentes linguísticos, atualizará `web/data/news_updates.json` e republicará o site.

---

## Método B — Sem Usar o Terminal (GitHub Desktop ou Upload Web)

### Opção 1: GitHub Desktop (mais fácil no Windows)
1. Baixe e instale o [GitHub Desktop](https://desktop.github.com/).
2. Entre na sua conta GitHub.
3. Clique em **File → Add local repository...** e selecione a pasta `github_deploy`.
4. Clique em **Create a repository** (se solicitado), depois em **Publish repository**, escolha o nome, desmarque *Keep this code private* e publique.
5. Em seguida, faça os **Passos 3 e 5** acima no navegador.

### Opção 2: Upload pelo Navegador
* Como o site precisa incluir a pasta oculta `.github/workflows/update_radar.yml` (que o navegador costuma ignorar ao arrastar pastas), se optar por upload manual pelo site do GitHub, lembre-se de criar o arquivo `.github/workflows/update_radar.yml` via **Add file → Create new file** colando o conteúdo do arquivo desta pasta.

---

## Como Atualizar o Site Depois

Quando fizer alterações futuras no mapa ou na base de dados na pasta principal (`Mapa Aditivos`):
1. Copie os arquivos atualizados da pasta principal (`web/` e/ou `agents/`) para `github_deploy/` (ou use o script de atualização).
2. Dentro de `github_deploy`, rode:

```powershell
git add .
git commit -m "Atualização da base / interface"
git push
```

Em cerca de 1 minuto o GitHub Actions republicará a nova versão automaticamente.

---

## Domínio Próprio (Opcional)
Se quiser usar um domínio institucional ou personalizado (ex.: `observatorio.seudominio.org`):
1. No provedor DNS do domínio, crie um registro `CNAME` apontando para `SEU_USUARIO.github.io`.
2. No GitHub, vá em **Settings → Pages → Custom domain**, informe o domínio e marque **Enforce HTTPS**.
