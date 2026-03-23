import pandas as pd
import time
import re
import os
import random
import requests
import fitz  # PyMuPDF
import winsound
import shutil
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager

# --- CONFIGURAÇÕES ---
ARQUIVO_ENTRADA = 'ListaServidores.csv'
ARQUIVO_SAIDA = 'professores_enriquecidos.xlsx'
URL_TCE = 'https://virtual.tce.sc.gov.br/pwa/#/processo'

def alertar_captcha(indice):
    print(f"\n\n{'!'*60}")
    print(f"🚨 BLOQUEIO REAL DETECTADO NO REGISTRO {indice}!")
    print(f"Resolva o CAPTCHA no Chrome e aguarde os resultados aparecerem.")
    print(f"{'!'*60}\n")
    for _ in range(4): winsound.Beep(1200, 300)
    input("👉 Após resolver e ver os resultados na tela, aperte ENTER aqui...")
    time.sleep(2)

def extrair_dados_texto(texto, cpf_mascarado):
    cpfs = re.findall(r'\d{3}\.\d{3}\.\d{3}-\d{2}', texto)
    digitos_mask = re.sub(r'\D', '', str(cpf_mascarado))
    
    cpf_final = "Não encontrado"
    for c in cpfs:
        if re.sub(r'\D', '', c).endswith(digitos_mask):
            cpf_final = c
            break
    if cpf_final == "Não encontrado" and cpfs: 
        cpf_final = f"Verificar: {cpfs[0]}"
    
    ato = re.search(r'(?i)Ato\s*n[º°]?\s*(\d+[\.\d]*)', texto)
    par = "Sim" if any(t in texto.upper() for t in ["PARIDADE", "INTEGRAIS", "EC 41/03"]) else "Não"
    vpni = "Sim" if "VPNI" in texto.upper() or "VANTAGEM PESSOAL" in texto.upper() else "Não"
    
    return {"CPF_C": cpf_final, "Ato": ato.group(0) if ato else "Não identificado", "Par": par, "V": vpni}

def configurar_driver():
    opts = Options()
    opts.add_argument("--start-maximized")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option('useAutomationExtension', False)
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=opts)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver

def iniciar_automacao():
    if not os.path.exists(ARQUIVO_ENTRADA): return print("❌ CSV não encontrado")
    
    print("🔄 Carregando dados...")
    # Lê os dados já forçando tudo a ser string para evitar os malditos NaNs numéricos
    if os.path.exists(ARQUIVO_SAIDA):
        df = pd.read_excel(ARQUIVO_SAIDA, engine='openpyxl', dtype=str)
    else:
        df = pd.read_csv(ARQUIVO_ENTRADA, sep=None, engine='python', encoding='latin-1', dtype=str)
        df.columns = [c.strip() for c in df.columns]

    # Preenche qualquer buraco que sobrou de forma bruta
    df = df.fillna("")
    df = df.replace("nan", "")

    novas_colunas = ['CPF_Completo', 'Ato_Aposentadoria', 'Paridade', 'VPNI', 'Status_Busca']
    for col in novas_colunas:
        if col not in df.columns: 
            df[col] = ""

    # Limpa da fila os "Não encontrados"
    total_antes = len(df)
    df = df[df['Status_Busca'].str.strip() != "Não encontrado"]
    total_depois = len(df)
    if total_antes != total_depois:
        print(f"🗑️ Foram ELIMINADOS {total_antes - total_depois} registros (Não encontrado) da fila!")

    driver = configurar_driver()
    wait = WebDriverWait(driver, 10)
    total = len(df)
    
    contador_sessao = 0

    print(f"\n🚀 Iniciando processamento de {total} registros válidos...\n")

    try:
        for index, row in df.iterrows():
            status_atual = str(row['Status_Busca']).strip()
            
            if status_atual == "Sucesso":
                continue

            cpf_pesquisa = str(row['Nome']).strip()

            contador_sessao += 1
            if contador_sessao > 40:
                print("\n🔄 Limite de 40 buscas atingido! Fechando e reabrindo o Chrome...")
                driver.quit()
                time.sleep(3)
                driver = configurar_driver()
                wait = WebDriverWait(driver, 10)
                contador_sessao = 1

            print(f"[{contador_sessao}/40 na sessão] 🔍 Buscando: {cpf_pesquisa}", end=" ", flush=True)

            try:
                try:
                    driver.get(URL_TCE)
                except Exception:
                    print(f"⚠️ Conexão perdida. Reiniciando driver...")
                    driver.quit()
                    driver = configurar_driver()
                    wait = WebDriverWait(driver, 10)
                    driver.get(URL_TCE)
                
                captchas = driver.find_elements(By.CLASS_NAME, "gs-captcha-msg")
                if captchas and captchas[0].is_displayed():
                    alertar_captcha(contador_sessao)
                
                aba = wait.until(EC.element_to_be_clickable((By.XPATH, "//div[contains(@class,'mat-tab-label-content') and contains(text(),'Textual')]")))
                driver.execute_script("arguments[0].click();", aba)

                campo = wait.until(EC.element_to_be_clickable((By.ID, "gsc-i-id1")))
                campo.clear()
                
                termo = f'"{cpf_pesquisa}" AND (Aposentadoria OR VPNI)'
                campo.send_keys(termo)
                campo.send_keys(Keys.ENTER)

                time.sleep(random.uniform(2, 4.5))

                captchas = driver.find_elements(By.CLASS_NAME, "gs-captcha-msg")
                if captchas and captchas[0].is_displayed():
                    alertar_captcha(contador_sessao)

                resultados = driver.find_elements(By.CSS_SELECTOR, ".gsc-webResult .gs-title a.gs-title")

                if resultados:
                    url_res = resultados[0].get_attribute("href")
                    if url_res.lower().endswith(".pdf"):
                        res = requests.get(url_res, timeout=12)
                        with fitz.open(stream=res.content, filetype="pdf") as doc:
                            texto = "".join([p.get_text() for p in doc])
                    else:
                        driver.execute_script("arguments[0].click();", resultados[0])
                        time.sleep(4)
                        if len(driver.window_handles) > 1:
                            driver.switch_to.window(driver.window_handles[1])
                            texto = driver.find_element(By.TAG_NAME, "body").text
                            driver.close()
                            driver.switch_to.window(driver.window_handles[0])
                        else:
                            texto = driver.find_element(By.TAG_NAME, "body").text

                    dados = extrair_dados_texto(texto, cpf_pesquisa)
                    # CORREÇÃO CRÍTICA AQUI: Usando .loc para garantir a gravação
                    df.loc[index, 'CPF_Completo'] = str(dados['CPF_C'])
                    df.loc[index, 'Ato_Aposentadoria'] = str(dados['Ato'])
                    df.loc[index, 'Paridade'] = str(dados['Par'])
                    df.loc[index, 'VPNI'] = str(dados['V'])
                    df.loc[index, 'Status_Busca'] = "Sucesso"
                    print("✅")
                else:
                    df.loc[index, 'Status_Busca'] = "Não encontrado"
                    print("❓")

            except Exception as e:
                print(f"⚠️ Erro no processamento. Pulando...")
                df.loc[index, 'Status_Busca'] = "Erro"
                try:
                    if len(driver.window_handles) > 1:
                        driver.switch_to.window(driver.window_handles[-1]); driver.close()
                        driver.switch_to.window(driver.window_handles[0])
                except: pass

            # Salva de 10 em 10
            if contador_sessao % 10 == 0:
                try:
                    df.to_excel(ARQUIVO_SAIDA, index=False, engine='openpyxl')
                except Exception as ex:
                    print(f" Erro ao salvar arquivo (Feche o Excel!): {ex}")

    except KeyboardInterrupt:
        print("\n\n🛑 PROCESSO PAUSADO PELO USUÁRIO (Ctrl+C).")

    finally:
        try:
            df.to_excel(ARQUIVO_SAIDA, index=False, engine='openpyxl')
        except: pass
        try: driver.quit()
        except: pass
        print("\n🏁 Processo Finalizado!")

if __name__ == "__main__":
    iniciar_automacao()