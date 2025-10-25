from botcity.web import WebBot, Browser, By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import pandas as pd
from pathlib import Path
import time
import logging
import shutil
import urllib.request

# Configuração de Log Básico
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
log = logging.getLogger(__name__)


class BotDesafioRPA(WebBot):
    def action(self, execution=None):
        # 1. Configurar e Abrir Navegador
        log.info("Iniciando a automação...")
        nome_arquivo_excel = "challenge.xlsx"

        try:
            # Caminho de download
            diretorio_temporario = Path.cwd() / "downloads_temp"
            diretorio_temporario.mkdir(exist_ok=True)
            log.info(f"Diretório de download configurado em: {diretorio_temporario}")

            # Configurar ChromeDriver
            caminhos_possiveis = [
                Path.cwd() / "chromedriver.exe",
                Path.home() / "Downloads" / "chromedriver-win64" / "chromedriver.exe",
            ]
            for caminho in caminhos_possiveis:
                if caminho.exists():
                    self.driver_path = str(caminho.resolve())
                    log.info(f"Caminho do driver definido para: {self.driver_path}")
                    break
            else:
                raise FileNotFoundError(
                    "ChromeDriver não encontrado. Baixe em https://chromedriver.chromium.org/"
                )

            # Configurar preferências do Chrome
            self.driver_arguments = [
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--headless",  # Comente para depuração visual
            ]
            self.driver_experimental_options = {
                "prefs": {
                    "download.default_directory": str(diretorio_temporario.resolve()),
                    "download.prompt_for_download": False,
                    "download.directory_upgrade": True,
                    "safebrowsing.enabled": True,
                    "profile.default_content_setting_values.automatic_downloads": 1,
                }
            }

            self.browse("https://rpachallenge.com/")

            # 2. Localizar e Baixar o Excel
            log.info("Procurando link do Excel para download...")
            seletor_download = By.CSS_SELECTOR, "a[href*='.xlsx']"
            elemento_download = WebDriverWait(self.driver, 20).until(
                EC.element_to_be_clickable(seletor_download)
            )
            url_excel = elemento_download.get_attribute("href")

            caminho_arquivo_excel = diretorio_temporario / nome_arquivo_excel
            if url_excel:
                log.info(f"Baixando Excel diretamente de: {url_excel}")
                urllib.request.urlretrieve(url_excel, str(caminho_arquivo_excel))
                log.info("Download direto do Excel realizado.")
            else:
                elemento_download.click()
                log.info("Clique em 'Download Excel' realizado.")

            # Verificar download
            log.info(f"Esperando o arquivo '{nome_arquivo_excel}' ser baixado...")
            tempo_espera = 60
            tempo_aguardado = 0
            while not caminho_arquivo_excel.exists() and tempo_aguardado < tempo_espera:
                time.sleep(1)
                tempo_aguardado += 1

            if not caminho_arquivo_excel.exists():
                raise RuntimeError(
                    f"Timeout: arquivo {nome_arquivo_excel} não foi encontrado em {diretorio_temporario}"
                )

            # Validar integridade do arquivo
            try:
                pd.read_excel(caminho_arquivo_excel)
                log.info("Download do Excel concluído e arquivo válido.")
            except Exception as e:
                raise RuntimeError(f"Erro ao validar o arquivo Excel: {e}")

            # 3. Ler o Arquivo Excel
            log.info(f"Lendo o arquivo Excel em: {caminho_arquivo_excel}")
            dados_excel = pd.read_excel(caminho_arquivo_excel.resolve())
            log.info(f"Total de {len(dados_excel)} linhas de dados carregadas.")
            log.info(f"Colunas do Excel: {list(dados_excel.columns)}")

            # 4. Clicar no Botão "START"
            log.info("Procurando e clicando no botão 'START'...")
            seletor_iniciar = By.XPATH, "//button[text()='Start']"
            WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(seletor_iniciar)
            ).click()
            log.info("Botão 'START' clicado. O desafio começou!")
            self.wait(1000)

            # 5. Iterar e Preencher o Formulário
            dados_excel.columns = [col.strip() for col in dados_excel.columns]
            mapeamento_campos = {
                "First Name": "labelFirstName",
                "Last Name": "labelLastName",
                "Company Name": "labelCompanyName",
                "Role in Company": "labelRole",
                "Address": "labelAddress",
                "Email": "labelEmail",
                "Phone Number": "labelPhone",
            }

            for indice_linha, linha in dados_excel.iterrows():
                log.info(f"Preenchendo linha {indice_linha + 1}/{len(dados_excel)}...")
                for coluna_excel, atributo_input in mapeamento_campos.items():
                    try:
                        valor_campo = str(
                            linha[coluna_excel] if pd.notna(linha[coluna_excel]) else ""
                        )
                        seletor_input = (
                            By.XPATH,
                            f"//input[@ng-reflect-name='{atributo_input}']",
                        )
                        campo_input = WebDriverWait(self.driver, 5).until(
                            EC.visibility_of_element_located(seletor_input)
                        )
                        campo_input.clear()
                        campo_input.send_keys(valor_campo)
                        log.debug(
                            f"Campo '{coluna_excel}' preenchido com '{valor_campo}'."
                        )
                    except TimeoutException:
                        log.warning(
                            f"Campo '{coluna_excel}' não encontrado na linha {indice_linha + 1}."
                        )
                        continue

                # Clicar em Submit
                try:
                    seletor_enviar = By.XPATH, "//input[@type='submit']"
                    WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable(seletor_enviar)
                    ).click()
                    log.info(f"Submissão da linha {indice_linha + 1} concluída.")
                    self.wait(500)
                except TimeoutException:
                    log.error(
                        f"Botão 'Submit' não encontrado na linha {indice_linha + 1}."
                    )
                    continue

            # 6. Validar Resultado Final
            log.info("Verificando resultado final...")
            try:
                resultado = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located(
                        (By.XPATH, "//div[contains(text(), 'Congratulations')]")
                    )
                )
                log.info(f"Resultado final: {resultado.text}")
                self.screenshot(str(Path.cwd() / "log_erro" / "sucesso_final.png"))
            except TimeoutException:
                log.warning(
                    "Mensagem de sucesso não encontrada. Verificando pontuação..."
                )
                try:
                    pontuacao = self.find_element(
                        By.XPATH, "//div[contains(@class, 'score')]", waiting_time=5000
                    )
                    log.info(f"Pontuação final: {pontuacao.text}")
                    self.screenshot(
                        str(Path.cwd() / "log_erro" / "pontuacao_final.png")
                    )
                except Exception as e:
                    log.error(f"Não foi possível verificar pontuação final: {e}")

            log.info("Automação concluída com sucesso!")

        except Exception as e:
            log.error(f"Erro inesperado durante a execução: {e}", exc_info=True)
            diretorio_log_erro = Path.cwd() / "log_erro"
            diretorio_log_erro.mkdir(exist_ok=True)
            caminho_screenshot = (
                diretorio_log_erro
                / f"erro_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.png"
            )
            try:
                self.screenshot(str(caminho_screenshot))
                log.info(f"Captura de tela do erro salva em: {caminho_screenshot}")
            except Exception as ss_e:
                log.error(f"Não foi possível salvar a captura de tela do erro: {ss_e}")

        finally:
            log.info("Fechando o navegador e limpando arquivos temporários...")
            self.stop_browser()
            try:
                shutil.rmtree(diretorio_temporario, ignore_errors=True)
                log.info(f"Diretório temporário removido: {diretorio_temporario}")
            except Exception as clean_e:
                log.warning(
                    f"Não foi possível remover arquivos/diretórios temporários: {clean_e}"
                )

            log.info("Automação finalizada.")


if __name__ == "__main__":
    BotDesafioRPA().action()
