import flet as ft

def navegar_sidebar(page: ft.Page, on_change_callback):

    TRANSLATIONS = {
        "pt": {
            "home": "Início",
            "settings": "Configurações",
            "logout": "Sair",
            "delete": "Deletar Conta",
            "language": "Alterar idioma",
        },
        "en": {
            "home": "Home",
            "settings": "Settings",
            "logout": "Logout",
            "delete": "Delete Account",
            "language": "Change Language",
        }
    }

    # Define padrão se não existir
    if not hasattr(page, "lang"):
        page.lang = "pt"

    t = TRANSLATIONS[page.lang]

    return ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        bgcolor=ft.Colors.with_opacity(0.5, ft.Colors.BLUE_200),
        min_width=100,
        group_alignment=-1.0,
        destinations=[
            ft.NavigationRailDestination(icon=ft.Icons.HOME, label=t["home"]),
            ft.NavigationRailDestination(icon=ft.Icons.SETTINGS, label=t["settings"]),
            ft.NavigationRailDestination(icon=ft.Icons.LOGOUT, label=t["logout"]),
            ft.NavigationRailDestination(icon=ft.Icons.DELETE, label=t["delete"]),
            ft.NavigationRailDestination(icon=ft.Icons.LANGUAGE, label=t["language"]),
        ],
        on_change=on_change_callback
    )