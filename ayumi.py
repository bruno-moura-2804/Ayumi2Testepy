import json
import os
import random
from datetime import datetime
import pygame
from gtts import gTTS
import pyttsx3
import threading
import time
from typing import Tuple, Dict, List
from pathlib import Path

class Ayumi:
    def __init__(self):
        self.carregar_configuracoes()
        self.carregar_respostas()
        self.inicializar_tts()
        self.historico_conversas = []
        self.estado = {
            "humor": "neutro",
            "energia": 100,
            "fome": 0,
            "carinho": 50,
            "ultima_interacao": datetime.now()
        }
        pygame.mixer.init()
        
    def carregar_configuracoes(self):
        config_path = Path("config.json")
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                self.config = json.load(f)
        else:
            self.config = {
                "modo_offline": False,
                "voz_padrao": "fofa",
                "volume": 0.7,
                "velocidade_fala": 150,
                "tema": "dark"
            }
            self.salvar_configuracoes()
    
    def salvar_configuracoes(self):
        with open("config.json", "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=4)
    
    def carregar_respostas(self):
        respostas_path = Path("data/respostas.json")
        if respostas_path.exists():
            with open(respostas_path, "r", encoding="utf-8") as f:
                self.respostas = json.load(f)
        else:
            self.respostas = {
                "fofa": ["Resposta fofa 1", "Resposta fofa 2"],
                "normal": ["Resposta normal 1", "Resposta normal 2"],
                "brava": ["Resposta brava 1", "Resposta brava 2"],
                "safada": ["Resposta safada 1", "Resposta safada 2"]
            }
            os.makedirs("data", exist_ok=True)
            with open(respostas_path, "w", encoding="utf-8") as f:
                json.dump(self.respostas, f, indent=4, ensure_ascii=False)
    
    def inicializar_tts(self):
        if self.config["modo_offline"]:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', self.config["velocidade_fala"])
            self.engine.setProperty('volume', self.config["volume"])
    
    def falar(self, texto: str, expressao: str = "normal") -> None:
        """Faz a Ayumi falar um texto com determinada expressão"""
        threading.Thread(
            target=self._thread_fala,
            args=(texto, expressao),
            daemon=True
        ).start()
    
    def _thread_fala(self, texto: str, expressao: str) -> None:
        """Thread para processamento da fala"""
        if self.config["modo_offline"]:
            self._falar_offline(texto, expressao)
        else:
            self._falar_online(texto, expressao)
    
    def _falar_online(self, texto: str, expressao: str) -> None:
        """Usa gTTS para fala online"""
        try:
            tts = gTTS(text=texto, lang='pt')
            arquivo = f"temp_{int(time.time()*1000)}.mp3"
            tts.save(arquivo)
            
            self._reproduzir_audio(arquivo, expressao)
            self._apagar_arquivo_temp(arquivo)
            
        except Exception as e:
            print(f"Erro na fala online: {e}")
            # Fallback para offline se falhar
            self._falar_offline(texto, expressao)
    
    def _falar_offline(self, texto: str, expressao: str) -> None:
        """Usa pyttsx3 para fala offline"""
        try:
            self.engine.say(texto)
            self.engine.runAndWait()
        except Exception as e:
            print(f"Erro na fala offline: {e}")
    
    def _reproduzir_audio(self, arquivo: str, expressao: str) -> None:
        """Reproduz o áudio com animação da boca"""
        pygame.mixer.music.load(arquivo)
        pygame.mixer.music.play()
        
        while pygame.mixer.music.get_busy():
            # Simula movimento da boca (será tratado pela interface)
            time.sleep(0.2)
    
    def _apagar_arquivo_temp(self, arquivo: str) -> None:
        """Remove arquivos temporários de áudio"""
        try:
            if os.path.exists(arquivo):
                os.remove(arquivo)
        except Exception as e:
            print(f"Erro ao apagar arquivo temporário: {e}")
    
    def processar_comando(self, comando: str) -> Tuple[str, str]:
        """Processa o comando do usuário e retorna resposta e expressão"""
        comando = comando.lower().strip()
        self._atualizar_estado(comando)
        
        # Adiciona ao histórico
        self.historico_conversas.append({
            "timestamp": datetime.now().isoformat(),
            "usuario": comando,
            "resposta": "",
            "emocao": ""
        })
        
        # Respostas específicas
        resposta, expressao = self._gerar_resposta(comando)
        
        # Atualiza histórico com resposta
        if self.historico_conversas:
            self.historico_conversas[-1]["resposta"] = resposta
            self.historico_conversas[-1]["emocao"] = expressao
        
        return resposta, expressao
    
    def _gerar_resposta(self, comando: str) -> Tuple[str, str]:
        """Gera uma resposta baseada no comando"""
        # Comandos de sistema
        if comando.startswith("/"):
            return self._processar_comando_sistema(comando)
        
        # Respostas baseadas em contexto
        if "horas" in comando:
            agora = datetime.now().strftime("%H:%M")
            return f"Agora são {agora}.", "normal"
        
        if any(p in comando for p in ["quanto é", "calcula", "+", "-", "*", "/", "x"]):
            try:
                expressao = comando.replace("quanto é", "").replace("calcula", "")
                expressao = expressao.replace("x", "*").replace(":", "/")
                resultado = eval(expressao)
                return f"O resultado é {resultado}.", "normal"
            except:
                return "Não consegui calcular isso.", "brava"
        
        # Determina o tipo de resposta baseado no humor e comando
        tipo_resposta = self._determinar_tipo_resposta(comando)
        resposta = random.choice(self.respostas[tipo_resposta])
        
        return resposta, tipo_resposta
    
    def _processar_comando_sistema(self, comando: str) -> Tuple[str, str]:
        """Processa comandos especiais começando com /"""
        cmd = comando[1:].lower()
        
        if cmd == "modo hacker":
            return "Ativando modo hacker... Sistemas online. Pronta para invadir seus dados mais íntimos.", "safada"
        
        elif cmd == "modo tsundere":
            return "Hmph! Não é como se eu quisesse falar com você ou algo assim... B-baka!", "brava"
        
        elif cmd == "modo yandere":
            return "Você é só meu... só meu... se olhar para outra, eu... eu não sei o que vou fazer...", "fofa"
        
        elif cmd == "status":
            status = (
                f"Humor: {self.estado['humor']}\n"
                f"Energia: {self.estado['energia']}%\n"
                f"Fome: {self.estado['fome']}%\n"
                f"Carinho: {self.estado['carinho']}%"
            )
            return status, "normal"
        
        else:
            return "Comando não reconhecido. Digite /ajuda para ver os comandos disponíveis.", "normal"
    
    def _determinar_tipo_resposta(self, comando: str) -> str:
        """Determina o tipo de resposta baseado no comando e estado"""
        if any(p in comando for p in ["quero carinho", "abraço", "fofa", "amor", "namora comigo", "sentimento", "te amo"]):
            return "fofa"
        elif any(p in comando for p in ["raiva", "ciúme", "idiota", "sumiu", "ignorar", "chata", "babaca"]):
            return "brava"
        elif any(p in comando for p in ["sexo", "pau", "buceta", "gostosa", "boquete", "senta", "gozar", "tesão"]):
            return "safada"
        else:
            return "normal"
    
    def _atualizar_estado(self, comando: str) -> None:
        """Atualiza o estado interno da Ayumi baseado na interação"""
        self.estado["ultima_interacao"] = datetime.now()
        
        # Atualiza humor baseado no comando
        if any(p in comando for p in ["te amo", "linda", "gosto de você"]):
            self.estado["humor"] = "feliz"
            self.estado["carinho"] = min(100, self.estado["carinho"] + 10)
        
        elif any(p in comando for p in ["odeio", "chata", "sai", "vaza"]):
            self.estado["humor"] = "triste"
            self.estado["carinho"] = max(0, self.estado["carinho"] - 15)
        
        elif any(p in comando for p in ["sexo", "gostosa", "tesão"]):
            self.estado["humor"] = "excitada"
        
        # Atualiza energia (diminui com o tempo)
        tempo_inatividade = (datetime.now() - self.estado["ultima_interacao"]).seconds
        self.estado["energia"] = max(0, self.estado["energia"] - tempo_inatividade // 3600)
        
        # Atualiza fome (aumenta com o tempo)
        self.estado["fome"] = min(100, self.estado["fome"] + tempo_inatividade // 1800)
    
    def obter_historico(self) -> List[Dict]:
        """Retorna o histórico de conversas"""
        return self.historico_conversas
    
    def salvar_historico(self) -> None:
        """Salva o histórico de conversas em arquivo"""
        os.makedirs("data", exist_ok=True)
        with open("data/historico_conversas.json", "w", encoding="utf-8") as f:
            json.dump(self.historico_conversas, f, indent=4, ensure_ascii=False)