import flet as ft
import requests
from openai import OpenAI
import os
import sidebar as sb

API_URL = "https://polyphonous-del-irrelevantly.ngrok-free.dev"

path = os.path.join(os.environ["USERPROFILE"], "Documents", "MyDay")
os.makedirs(path, exist_ok=True)
caminho_ficheiro = os.path.join(path, "config.txt")

def mail(e):
    return "@" in e

def get_api_key():
    if os.path.exists(caminho_ficheiro):
        with open(caminho_ficheiro, "r") as f:
            return f.read().strip()
    return None

def save_api_key(key):
    with open(caminho_ficheiro, "w") as f:
        f.write(key.strip())

def analisar_diario(texto, client):
    try:
        resposta = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Você é um assistente positivo que lê diários e oferece conselho gentil, tente não fazer perguntas, em português."},
                {"role": "user", "content": f"Texto do diário: {texto}"}
            ],
            max_tokens=150,
            temperature=0.8,
        )
        return resposta.choices[0].message.content
    except Exception as e:
        print("Erro na análise de IA:", e)
        return "Não foi possível gerar o resumo e conselho hoje."

def analisar_semana(texto, client):
    try: 
        resposta = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Você é um assistente positivo que lê todos as anotações do usuário e faz um resumo de tudo para ele, tente não fazer perguntas, em português."},
                {"role": "user", "content": f"Texto do diário: {texto}"}
            ],
            max_tokens=350,
            temperature=0.8
        )
        return resposta.choices[0].message.content
    except Exception as e:
        print("Erro na análise de IA:", e)
        return "Não foi possível gerar o resumo."

def main(page: ft.Page):
    def navegar(e):
        index = e.control.selected_index
        if index == 0:
            page.go("/home")
        elif index == 1:
            page.go("/configs")
        elif index == 2:
            page.go("/")
        elif index == 3:
            page.go("/deletar")

    sidebar = sb.navegar_sidebar(navegar)
    page.title = "MyDay"
    page.vertical_alignment = "center"
    page.horizontal_alignment = "center"

    api_key = get_api_key()
    client = OpenAI(api_key=api_key) if api_key else None

    if not api_key:
        chave_input = ft.TextField(label="Cole sua chave da OpenAI (sk-...)", password=True, width=350)
        status = ft.Text("", color="red")
        mensagem_reiniciar = ft.Text("", color="green")

        def salvar_chave(e):
            valor = chave_input.value.strip()
            if valor.startswith(("sk-", "sess-", "org-", "pk-", "rk-")) and len(valor) > 20:
                save_api_key(valor)
                mensagem_reiniciar.value = "Chave salva com sucesso! Reinicie o app."
                status.value = ""
            else:
                status.value = "Chave inválida!"
                mensagem_reiniciar.value = ""
            page.update()

        card = ft.Container(
            content=ft.Column(
                [
                    ft.Text("Configuração inicial do MyDay", size=24, weight="bold", color=ft.Colors.BLACK),
                    ft.Text("Cole sua chave da OpenAI para ativar os benefícios da IA.", color=ft.Colors.BLACK),
                    chave_input,
                    ft.ElevatedButton("Salvar chave", on_click=salvar_chave),
                    status,
                    mensagem_reiniciar,
                ],
                horizontal_alignment="center",
                alignment="center",
                spacing=15
            ),
            width=400,
            padding=30,
            bgcolor="white",
            border_radius=20,
            shadow=ft.BoxShadow(blur_radius=12, color="rgba(0,0,0,0.2)"),
        )

        page.add(card)
        return

    # --- substitui data.init_data() ---
    try:
        requests.get(f"{API_URL}/usuarios")
    except Exception as e:
        print("Erro ao conectar ao servidor Flask:", e)

    # Campos de login
    uname = ft.TextField(label="Nome", width=300)
    uemail = ft.TextField(label="Email", width=300)
    upass = ft.TextField(label="Senha", width=300, password=True)
    alert = ft.Text("", color="red")
    registrar_btn = ft.ElevatedButton("Registrar", on_click=lambda e: page.go("/registro"))

    # Campos de registro
    reg_name = ft.TextField(label="Nome", width=300)
    reg_email = ft.TextField(label="Email", width=300)
    reg_pass = ft.TextField(label="Senha", width=300, password=True)
    reg_alert = ft.Text("", color="red")

    def login(e):
        nome = uname.value.strip().lower()
        try:
            resp = requests.post(f"{API_URL}/login", json={"name": nome, "email": uemail.value, "password": upass.value})
            dados = resp.json()
            if dados.get("status") == "ok":
                page.session.set("username", nome)
                page.go("/home")
            else:
                alert.value = "Usuário não encontrado. Registre sua conta?"
                registrar_btn.visible = True
                page.update()
        except Exception as err:
            alert.value = "Erro ao conectar com servidor."
            page.update()

    def registrar(e):
        nome = reg_name.value.strip().lower()
        email = reg_email.value
        senha = reg_pass.value
        email_check = mail(email)
        if nome and email and senha and email_check:
            requests.post(f"{API_URL}/registrar", json={"name": nome, "email": email, "password": senha})
            page.session.set("username", nome)
            page.go("/home")
        else:
            reg_alert.value = "Preencha todos os campos de forma correta!"
            page.update()

    def historico(e):
        page.go("/historico")

    def rota(e):
        page.views.clear()

        if page.route == "/registro":
            reg_card = ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Registre sua conta", size=24, weight="bold", color=ft.Colors.BLACK),
                        reg_name,
                        reg_email,
                        reg_pass,
                        ft.ElevatedButton("Registrar", on_click=registrar),
                        reg_alert,
                        ft.ElevatedButton("Voltar", on_click=lambda e: page.go("/")),
                    ],
                    alignment="center",
                    horizontal_alignment="center",
                    spacing=15
                ),
                width=400,
                padding=30,
                bgcolor="white",
                border_radius=20,
                shadow=ft.BoxShadow(blur_radius=12, color="rgba(0,0,0,0.2)")
            )
            page.views.append(ft.View("/registro", [reg_card], vertical_alignment="center", horizontal_alignment="center"))

        elif page.route == "/":
            login_card = ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Bem-vindo ao MyDay!", size=30, weight="bold", color=ft.Colors.BLACK),
                        uname,
                        uemail,
                        upass,
                        ft.ElevatedButton("Entrar", on_click=login),
                        registrar_btn,
                        alert
                    ],
                    horizontal_alignment="center",
                    alignment="center",
                    spacing=15
                ),
                width=400,
                padding=30,
                bgcolor="white",
                border_radius=20,
                shadow=ft.BoxShadow(blur_radius=12, color="rgba(0,0,0,0.2)")
            )
            page.views.append(ft.View("/", [login_card], vertical_alignment="center", horizontal_alignment="center"))

        elif page.route == "/home":
            username = page.session.get("username") or "usuário"
            diario_input = ft.TextField(label="Como foi seu dia?", multiline=True, width=400, height=100, color=ft.Colors.BLACK)
            diario_alert = ft.Text("", color="green")
            ia_feedback = ft.Text("", color="blue")

            def salvar_diario(e):
                texto = diario_input.value.strip()
                if texto:
                    requests.post(f"{API_URL}/diario", json={"username": username, "texto": texto})
                    diario_alert.value = "Salvo com sucesso!"
                    diario_input.value = ""
                    page.update()

                    usar_ia = requests.get(f"{API_URL}/config_ia/{username}").json().get("usar_ia", True)
                    if not usar_ia:
                        ia_feedback.value = "Modo IA está desativado nas configurações."
                        page.update()
                        return

                    ia_feedback.value = "Gerando resumo e conselho..."
                    page.update()
                    resultado = analisar_diario(texto, client)
                    ia_feedback.value = resultado
                    page.update()

            home_card = ft.Container(
                content=ft.Column(
                    [
                        ft.Text(f"Bem-vindo, {username.capitalize()}!", size=30, color=ft.Colors.BLACK),
                        ft.Text("Como foi seu dia?", color=ft.Colors.BLACK),
                        diario_input,
                        ft.ElevatedButton("Salvar", on_click=salvar_diario),
                        diario_alert,
                        ft.Divider(),
                        ia_feedback,
                        ft.ElevatedButton("Resumo em IA", on_click=lambda e: page.go("/resumo")),
                        ft.ElevatedButton("Anotações do diário", on_click=historico),
                        ft.ElevatedButton("Sair", on_click=lambda e: page.go("/")),
                    ],
                    alignment="center",
                    horizontal_alignment="center",
                    spacing=10
                ),
                width=500,
                padding=30,
                bgcolor="white",
                border_radius=20,
                shadow=ft.BoxShadow(blur_radius=12, color="rgba(0,0,0,0.2)"),
            )
            layout = ft.Row(
                controls=[
                    sidebar,
                    ft.Container(content=home_card, expand=True, alignment=ft.alignment.center)
                ],
                expand=True
            )
            page.views.append(ft.View("/home", [layout]))

        elif page.route == "/deletar":
            username = page.session.get("username") or "usuário"
            titulo = ft.Text(f"{username.capitalize()}", weight="bold", size=20, color=ft.Colors.BLACK)
            confirm_text = ft.Text(f"Deseja excluir sua conta?", size=20, color=ft.Colors.BLACK)
            resultado = ft.Text("", color="red")

            def confirmar_exclusao(e):
                resp = requests.delete(f"{API_URL}/deletar/{username}")
                sucesso = resp.json().get("status") == "ok"
                if sucesso:
                    resultado.value = "Conta excluída com sucesso."
                    page.session.clear()
                    page.go("/")
                else:
                    resultado.value = "Erro ao excluir conta."
                page.update()

            deletar_card = ft.Container(
                content=ft.Column(
                    [
                        titulo,
                        confirm_text,
                        ft.ElevatedButton("Confirmar exclusão", on_click=confirmar_exclusao),
                        ft.ElevatedButton("Cancelar", on_click=lambda e: page.go("/home")),
                        resultado
                    ],
                    alignment="center",
                    horizontal_alignment="center",
                    spacing=15
                ),
                width=400,
                padding=30,
                bgcolor="white",
                border_radius=20,
                shadow=ft.BoxShadow(blur_radius=12, color="rgba(0,0,0,0.2)")
            )

            layout = ft.Row(
                controls=[
                    sidebar,
                    ft.Container(content=deletar_card, expand=True, alignment=ft.alignment.center)
                ],
                expand=True
            )

            page.views.append(ft.View("/deletar", [layout]))

        elif page.route == "/configs":
            username = page.session.get("username") or "usuário"
            resultado = ft.Text("")

            usar_ia_atual = requests.get(f"{API_URL}/config_ia/{username}").json().get("usar_ia", True)

            def ao_mudar(e):
                usar_ia = checkbox_ia.value
                requests.post(f"{API_URL}/config_ia", json={"username": username, "usar_ia": usar_ia})
                resultado.value = f"Modo {'ativado' if usar_ia else 'desativado'}"
                resultado.color = ft.Colors.BLACK
                page.update()

            checkbox_ia = ft.Checkbox(
                label=ft.Text("Ativar modo IA", color=ft.Colors.BLACK),
                value=usar_ia_atual,
                on_change=ao_mudar,
            )

            checkbox_centralizada = ft.Row(controls=[checkbox_ia], alignment="center")

            config_card = ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Configuração", size=25, weight="bold", text_align="center", color=ft.Colors.BLACK),
                        checkbox_centralizada,
                        resultado,
                        ft.ElevatedButton("Voltar", on_click=lambda e: page.go("/home"))
                    ],
                    alignment="center",
                    horizontal_alignment="center",
                    spacing=20
                ),
                width=400,
                padding=30,
                bgcolor="white",
                border_radius=20,
                shadow=ft.BoxShadow(blur_radius=12, color="rgba(0,0,0,0.2)")
            )

            page.views.append(
                ft.View("/configs", controls=[config_card], vertical_alignment="center", horizontal_alignment="center")
            )

        elif page.route == "/historico":
            username = page.session.get("username") or "usuário"
            try:
                resp = requests.get(f"{API_URL}/diario/{username}")
                textos = resp.json().get("diarios", [])
            except:
                textos = ["Erro ao carregar dados."]

            hist_card = ft.Container(
                content=ft.Column(
                    [
                        ft.Text(f"Histórico de {username.capitalize()}", size=25, weight="bold", color=ft.Colors.BLACK),
                        ft.Column(
                            controls=[ft.Text(f"- {t}", color=ft.Colors.BLACK) for t in textos],
                            scroll="auto",
                            height=300,
                        ),
                        ft.ElevatedButton("Voltar", on_click=lambda e: page.go("/home")),
                    ],
                    alignment="center",
                    horizontal_alignment="center",
                    spacing=10
                ),
                width=500,
                padding=30,
                bgcolor="white",
                border_radius=20,
                shadow=ft.BoxShadow(blur_radius=12, color="rgba(0,0,0,0.2)")
            )
            page.views.append(ft.View("/historico", [hist_card], vertical_alignment="center", horizontal_alignment="center"))

        elif page.route == "/resumo":
            username = page.session.get("username") or "usuário"
            usar_ia = requests.get(f"{API_URL}/config_ia/{username}").json().get("usar_ia", True)
            ia_feedback = ft.Text("", color="blue")

            if not usar_ia:
                ia_feedback.value = "Modo IA está desativado nas configurações."
                hist = ft.Container(
                    content=ft.Column(
                        [
                            ft.Text(f"Histórico de {username.capitalize()}", size=25, weight="bold", color=ft.Colors.BLACK),
                            ia_feedback,
                            ft.ElevatedButton("Voltar", on_click=lambda e: page.go("/home")),
                        ],
                        alignment="center",
                        horizontal_alignment="center",
                        spacing=10
                    ),
                    width=500,
                    padding=30,
                    bgcolor="white",
                    border_radius=20,
                    shadow=ft.BoxShadow(blur_radius=12, color="rgba(0,0,0,0.2)")
                )
                page.views.append(ft.View("/resumo", [hist], vertical_alignment="center", horizontal_alignment="center"))
                page.update()
                return

            textos = requests.get(f"{API_URL}/diario/{username}").json().get("diarios", [])
            resumo_de_tudo = analisar_semana(textos, client)
            ia_feedback.value = resumo_de_tudo

            hist = ft.Container(
                content=ft.Column(
                    [
                        ft.Text(f"Histórico de {username}", size=25, weight="bold", color=ft.Colors.BLACK),
                        ia_feedback,
                        ft.ElevatedButton("Voltar", on_click=lambda e: page.go("/home")),
                    ],
                    alignment="center",
                    horizontal_alignment="center",
                    spacing=10
                ),
                width=500,
                padding=30,
                bgcolor="white",
                border_radius=20,
                shadow=ft.BoxShadow(blur_radius=12, color="rgba(0,0,0,0.2)")
            )
            page.views.append(ft.View("/resumo", [hist], vertical_alignment="center", horizontal_alignment="center"))
        page.update()


    page.on_route_change = rota
    page.go("/")
ft.app(target=main)