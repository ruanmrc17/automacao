import pyautogui as py
import time
import json
import os
import subprocess
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

# --- PASSO 0: Pergunta ao Usuário ---
cidade_input = input("Digite o nome da cidade para verificar o clima: ").strip()

# Formata para a pesquisa (ex: "Clima em Pilar AL")
termo_pesquisa = f"Clima em {cidade_input}"

# --- PASSO 1: PyAutoGUI (Automação Visual) ---
print(f"Iniciando busca para: {cidade_input}...")
py.PAUSE = 1.0

# 1. Abre o Executar
py.hotkey('win', 'r')
time.sleep(1)

# 2. Configura caminhos (Cria perfil para salvar cookies e evitar bloqueio)
caminho_perfil = r"C:\Temp\PerfilChromeAutomacao"
if not os.path.exists(caminho_perfil):
    os.makedirs(caminho_perfil)

# Comando mágico: Abre Chrome com porta 9222 aberta para o Selenium entrar depois
# Nota: "chrome.exe" geralmente funciona se estiver no PATH, senão precisa do caminho completo
comando = f'chrome.exe --remote-debugging-port=9222 --user-data-dir="{caminho_perfil}"'

# 3. Digita e abre
py.write(comando, interval=0.01)
py.press('enter')

# 4. Espera o navegador abrir visualmente
time.sleep(3)

# 5. Foca na barra de endereços e pesquisa o que o usuário digitou
py.hotkey('ctrl', 'l')
py.write(termo_pesquisa, interval=0.1)
py.press('enter')

# 6. Espera o Google carregar os resultados
time.sleep(4)

# 7. Screenshot
try:
    img = py.screenshot()
    img.save(f'previsao_{cidade_input}.png') # Salva com o nome da cidade
    print("Screenshot salvo.")
except:
    print("Erro ao salvar screenshot (prosseguindo sem foto).")

# --- PASSO 2: Selenium (Extração de Dados) ---
print("Extraindo dados...")

chrome_options = Options()
# Conecta ao navegador que ACABAMOS de abrir
chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")

try:
    driver = webdriver.Chrome(options=chrome_options)
    
    # Pega o HTML da tela atual
    conteudo_html = driver.page_source
    soup = BeautifulSoup(conteudo_html, 'html.parser')

    # Função auxiliar para limpar texto
    def limpar(texto):
        return texto.replace('\u200b', '').strip() if texto else "N/A"

    # --- Extração ---
    # IDs do Widget do Google
    elem_loc = soup.find("div", id="wob_loc")
    elem_tm = soup.find("span", id="wob_tm")
    elem_pp = soup.find("span", id="wob_pp")
    elem_hm = soup.find("span", id="wob_hm")
    elem_ws = soup.find("span", id="wob_ws")

    # Obtém os valores brutos
    temp = limpar(elem_tm.text) if elem_tm else "?"
    chuva = limpar(elem_pp.text) if elem_pp else "N/A"
    umidade = limpar(elem_hm.text) if elem_hm else "N/A"
    vento = limpar(elem_ws.text) if elem_ws else "N/A"
    
    local_google = limpar(elem_loc.text) if elem_loc else ""

    # --- Lógica Inteligente para o Local ---
    # Se o Google retornou "Clima", "Weather" ou nada, usamos o que o usuário digitou.
    # Se o Google retornou algo útil (ex: "Pilar, Alagoas"), mantemos o do Google.
    if not local_google or local_google.lower() == "clima" or local_google.lower() == "weather":
        local_final = cidade_input.title() # Usa o input do usuário formatado (ex: pilar -> Pilar)
    else:
        local_final = local_google

    # Monta o JSON
    dados_clima = {
        "cidade_pesquisada": cidade_input,
        "local_obtido": local_final,
        "temperatura": f"{temp}°C",
        "chuva": chuva,
        "umidade": umidade,
        "vento": vento,
        "data_extracao": time.strftime("%Y-%m-%d %H:%M:%S"),
    }

    print("-" * 30)
    print(dados_clima)
    print("-" * 30)

    # Salva o arquivo
    nome_arquivo = f"dados_clima_{local_final}.json"
    with open(nome_arquivo, 'w', encoding='utf-8') as json_file:
        json.dump(dados_clima, json_file, ensure_ascii=False, indent=4)
        print(f"Arquivo '{nome_arquivo}' salvo com sucesso!")

except Exception as e:
    print(f"Erro na extração: {e}")
    print("DICA: Feche o Chrome totalmente antes de rodar o script.")

finally:
    driver = None # Libera a variável, mantém navegador aberto