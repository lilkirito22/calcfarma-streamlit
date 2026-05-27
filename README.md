# CalcFarma

Calculadora de farmácia e laboratório feita com Python + Streamlit.

**Funcionalidades:**
- Diluição (C₁V₁ = C₂V₂) — resolve qualquer variável com passo a passo
- Conversor de concentrações (%, mg/mL, µg/mL, ng/mL, g/L, mmol/L, mol/L)
- Calculadora de dose por peso (mg/kg) e por BSA — Mosteller (mg/m²)

---

## Como rodar localmente

```bash
pip install streamlit
streamlit run app.py
```

---

## Deploy gratuito no Streamlit Cloud

### Pré-requisitos
- Conta no [GitHub](https://github.com) (gratuita)
- Conta no [Streamlit Cloud](https://share.streamlit.io) (gratuita, login com GitHub)

### Passo a passo

**1. Criar repositório no GitHub**

1. Acesse [github.com/new](https://github.com/new)
2. Nome: `calcfarma` (ou qualquer nome)
3. Deixe **Public**
4. Clique em **Create repository**

**2. Fazer upload dos arquivos**

Na página do repositório criado:
1. Clique em **uploading an existing file**
2. Arraste os dois arquivos: `app.py` e `requirements.txt`
3. Clique em **Commit changes**

**3. Publicar no Streamlit Cloud**

1. Acesse [share.streamlit.io](https://share.streamlit.io)
2. Faça login com sua conta GitHub
3. Clique em **New app**
4. Selecione o repositório `calcfarma`
5. Branch: `main` · Arquivo: `app.py`
6. Clique em **Deploy**

Após ~1 minuto, você recebe um link público como:
```
https://seu-usuario-calcfarma-app-xxxx.streamlit.app
```

Esse link funciona em qualquer celular, sem instalação, sem senha.

---

## Estrutura do projeto

```
calcfarma/
├── app.py            # App principal
└── requirements.txt  # Dependências (só streamlit)
```
