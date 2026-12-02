
# Trabalho_Flask_API

## UserManager API

API REST desenvolvida em Python com Flask para gerenciamento básico de usuários.

## Funcionalidades

- Cadastro de usuários
- Login e geração de token JWT
- Listagem de usuários autenticada
- Exclusão de usuários autenticada

## Tecnologias utilizadas

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- python-jose
- Dynaconf
- Pytest

## Como executar

1. Clone o repositório:

   ```bash
   git clone https://github.com/viniciusluchtenberg/Trabalho_Flask_API.git
   ```

2. Acesse a pasta do projeto:

   ```bash
   cd Trabalho_Flask_API
   ```

3. Crie um ambiente virtual:

   ```bash
   python -m venv .venv
   ```

4. Ative o ambiente virtual no Windows:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

5. Instale as dependências:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Configure os arquivos `settings.toml` e `.secrets.toml`.

7. Inicie a aplicação:

   ```bash
   python -m flask --app app run --debug
   ```

A API ficará disponível em `http://127.0.0.1:5000`.

## Rotas

| Método | Rota | Descrição |
|---|---|---|
| POST | `/register` | Cadastra um usuário |
| POST | `/login` | Realiza o login e retorna um token |
| GET | `/users` | Lista os usuários (requer token JWT) |
| DELETE | `/users/<user_id>` | Exclui um usuário (requer token JWT) |

## Testes automatizados

O projeto utiliza pytest para realizar testes automatizados no módulo de cadastro de usuários.

Os testes verificam:
- Cadastro realizado com sucesso.
- Envio de dados inválidos.
- Cadastro de usuário duplicado.
- Tratamento de erros no banco de dados.

Para executar os testes, utilize o comando:

```bash
python -m pytest -v
