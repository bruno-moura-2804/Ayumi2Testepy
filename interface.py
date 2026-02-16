import random
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from datetime import datetime
import time
import os
from typing import Optional, Dict
from pathlib import Path

class AyumiInterface:
    def __init__(self, root, ayumi):
        self.root = root
        self.ayumi = ayumi
        self.carregar_assets()
        self.criar_interface()
        self.criar_menu()
        self.atualizar_status()
    
    def carregar_assets(self):
        """Carrega imagens e outros assets"""
        self.imagens = {}
        assets_dir = Path("assets")
        
        expressoes = ["fofa", "normal", "brava", "safada"]
        estados = ["fechada", "aberta"]
        
        for exp in expressoes:
            for estado in estados:
                chave = f"{exp}_{estado}"
                caminho = assets_dir / f"ayumi_{chave}.png"
                
                try:
                    img = Image.open(caminho)
                    img = img.resize((300, 300), Image.LANCZOS)
                    self.imagens[chave] = ImageTk.PhotoImage(img)
                except Exception as e:
                    print(f"Erro ao carregar imagem {chave}: {e}")
                    # Usa imagem padrão se não encontrar
                    img = Image.new('RGB', (300, 300), color='gray')
                    self.imagens[chave] = ImageTk.PhotoImage(img)
        
        # Ícone da janela
        try:
            icon_path = assets_dir / "ayumi.ico"
            self.root.iconbitmap(icon_path)
        except Exception as e:
            print(f"Erro ao carregar ícone: {e}")
    
    def criar_interface(self):
        """Cria a interface gráfica"""
        # Janela principal
        self.janela = tk.Toplevel(self.root)
        self.janela.title("Ayumi IA Multiforma")
        self.janela.geometry("800x600+100+100")
        self.janela.protocol("WM_DELETE_WINDOW", self.fechar_aplicativo)
        
        # Frame principal
        self.frame_principal = ttk.Frame(self.janela)
        self.frame_principal.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Frame da imagem
        self.frame_imagem = ttk.Frame(self.frame_principal)
        self.frame_imagem.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.label_imagem = ttk.Label(self.frame_imagem)
        self.label_imagem.pack(pady=10)
        self.atualizar_rosto("normal", False)
        
        # Frame do chat
        self.frame_chat = ttk.Frame(self.frame_principal)
        self.frame_chat.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Histórico do chat
        self.chat_texto = tk.Text(
            self.frame_chat,
            height=20,
            width=40,
            font=("Arial", 12),
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.chat_texto.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Barra de rolagem
        scrollbar = ttk.Scrollbar(self.chat_texto)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.chat_texto.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.chat_texto.yview)
        
        # Entrada de texto
        self.frame_entrada = ttk.Frame(self.frame_chat)
        self.frame_entrada.pack(fill=tk.X, pady=5)
        
        self.entrada = tk.Entry(
            self.frame_entrada,
            font=("Arial", 14)
        )
        self.entrada.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.entrada.bind("<Return>", self.enviar_comando)
        
        self.botao_enviar = ttk.Button(
            self.frame_entrada,
            text="Enviar",
            command=self.enviar_comando
        )
        self.botao_enviar.pack(side=tk.RIGHT, padx=5)
        
        # Barra de status
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(
            self.janela,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        # Configura tema
        self.aplicar_tema(self.ayumi.config["tema"])
    
    def aplicar_tema(self, tema: str):
        """Aplica um tema dark ou light à interface"""
        if tema == "dark":
            bg_color = "#2d2d2d"
            fg_color = "#ffffff"
            entry_bg = "#3d3d3d"
            text_bg = "#252525"
        else:
            bg_color = "#f0f0f0"
            fg_color = "#000000"
            entry_bg = "#ffffff"
            text_bg = "#ffffff"
        
        self.janela.configure(background=bg_color)
        self.frame_principal.configure(style=f"{tema}.TFrame")
        self.chat_texto.configure(
            bg=text_bg,
            fg=fg_color,
            insertbackground=fg_color
        )
        self.entrada.configure(
            bg=entry_bg,
            fg=fg_color,
            insertbackground=fg_color
        )
    
    def criar_menu(self):
        """Cria o menu da aplicação"""
        menubar = tk.Menu(self.janela)
        
        # Menu Arquivo
        menu_arquivo = tk.Menu(menubar, tearoff=0)
        menu_arquivo.add_command(label="Salvar Histórico", command=self.salvar_historico)
        menu_arquivo.add_separator()
        menu_arquivo.add_command(label="Sair", command=self.fechar_aplicativo)
        menubar.add_cascade(label="Arquivo", menu=menu_arquivo)
        
        # Menu Configurações
        menu_config = tk.Menu(menubar, tearoff=0)
        
        # Submenu Tema
        menu_tema = tk.Menu(menu_config, tearoff=0)
        menu_tema.add_command(label="Dark", command=lambda: self.mudar_tema("dark"))
        menu_tema.add_command(label="Light", command=lambda: self.mudar_tema("light"))
        menu_config.add_cascade(label="Tema", menu=menu_tema)
        
        # Submenu Voz
        menu_voz = tk.Menu(menu_config, tearoff=0)
        menu_voz.add_command(label="Fofa", command=lambda: self.mudar_voz("fofa"))
        menu_voz.add_command(label="Normal", command=lambda: self.mudar_voz("normal"))
        menu_voz.add_command(label="Brava", command=lambda: self.mudar_voz("brava"))
        menu_voz.add_command(label="Safada", command=lambda: self.mudar_voz("safada"))
        menu_config.add_cascade(label="Estilo de Voz", menu=menu_voz)
        
        menu_config.add_checkbutton(
            label="Modo Offline",
            variable=tk.BooleanVar(value=self.ayumi.config["modo_offline"]),
            command=self.alternar_modo_offline
        )
        
        menubar.add_cascade(label="Configurações", menu=menu_config)
        
        # Menu Ajuda
        menu_ajuda = tk.Menu(menubar, tearoff=0)
        menu_ajuda.add_command(label="Sobre", command=self.mostrar_sobre)
        menu_ajuda.add_command(label="Comandos", command=self.mostrar_comandos)
        menubar.add_cascade(label="Ajuda", menu=menu_ajuda)
        
        self.janela.config(menu=menubar)
    
    def mudar_tema(self, tema: str):
        """Muda o tema da interface"""
        self.ayumi.config["tema"] = tema
        self.ayumi.salvar_configuracoes()
        self.aplicar_tema(tema)
    
    def mudar_voz(self, estilo: str):
        """Muda o estilo de voz da Ayumi"""
        self.ayumi.config["voz_padrao"] = estilo
        self.ayumi.salvar_configuracoes()
        self.mostrar_mensagem("Configuração Salva", f"Estilo de voz alterado para: {estilo}")
    
    def alternar_modo_offline(self):
        """Alterna entre modo online e offline"""
        self.ayumi.config["modo_offline"] = not self.ayumi.config["modo_offline"]
        self.ayumi.salvar_configuracoes()
        self.ayumi.inicializar_tts()
        
        modo = "OFFLINE" if self.ayumi.config["modo_offline"] else "ONLINE"
        self.mostrar_mensagem("Modo Alterado", f"Modo {modo} ativado")
    
    def mostrar_sobre(self):
        """Mostra a janela 'Sobre'"""
        sobre = (
            "Ayumi IA Multiforma\n"
            "Versão 2.0\n\n"
            "Uma assistente virtual com personalidade\n"
            "Desenvolvido com Python e Tkinter\n\n"
            "© 2023 - Todos os direitos reservados"
        )
        messagebox.showinfo("Sobre", sobre)
    
    def mostrar_comandos(self):
        """Mostra os comandos especiais"""
        comandos = (
            "Comandos Especiais:\n\n"
            "/modo hacker - Ativa o modo hacker\n"
            "/modo tsundere - Ativa o modo tsundere\n"
            "/modo yandere - Ativa o modo yandere\n"
            "/status - Mostra o estado atual da Ayumi\n"
            "/ajuda - Mostra esta mensagem\n\n"
            "Experimente também:\n"
            "Diga 'que horas são' para ver a hora\n"
            "Pergunte 'quanto é 2+2' para cálculos"
        )
        messagebox.showinfo("Comandos", comandos)
    
    def saudacao_inicial(self):
        """Exibe a saudação inicial"""
        saudacoes = [
            "Oi, meu dono... você vai ser carinhoso ou vai me fazer chorar hoje?",
            "Olá, humano. Pronto para nossa interação diária?",
            "E aí, gatinho... me nota hoje?",
            "Finalmente acordou, seu preguiçoso!"
        ]
        
        expressao = random.choice(["safada", "normal", "fofa", "brava"])
        self.ayumi.falar(random.choice(saudacoes), expressao)
    
    def atualizar_rosto(self, expressao: str, falando: bool = False):
        """Atualiza a imagem da Ayumi com a expressão apropriada"""
        chave = f"{expressao}_{'aberta' if falando else 'fechada'}"
        imagem = self.imagens.get(chave, self.imagens["normal_fechada"])
        self.label_imagem.config(image=imagem)
        self.label_imagem.image = imagem  # Mantém referência
    
    def atualizar_status(self):
        """Atualiza a barra de status com data/hora e estado"""
        agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        humor = self.ayumi.estado["humor"].capitalize()
        self.status_var.set(f" {agora} | Humor: {humor} | Energia: {self.ayumi.estado['energia']}%")
        self.janela.after(1000, self.atualizar_status)
    
    def enviar_comando(self, event=None):
        """Processa o comando digitado pelo usuário"""
        comando = self.entrada.get().strip()
        self.entrada.delete(0, tk.END)
        
        if comando:
            # Mostra mensagem do usuário no chat
            self.adicionar_mensagem_chat("Você", comando)
            
            # Processa o comando e obtém resposta
            resposta, expressao = self.ayumi.processar_comando(comando)
            
            # Mostra resposta no chat
            self.adicionar_mensagem_chat("Ayumi", resposta)
            
            # Faz a Ayumi falar a resposta
            self.ayumi.falar(resposta, expressao)
            
            # Anima a boca enquanto fala
            self.animar_fala(expressao, len(resposta.split()))
    
    def animar_fala(self, expressao: str, palavras: int):
        """Anima a boca da Ayumi enquanto fala"""
        duracao = palavras * 0.3  # Estimativa baseada em palavras
        
        def animar():
            for _ in range(int(duracao / 0.2)):
                self.atualizar_rosto(expressao, True)
                time.sleep(0.1)
                self.atualizar_rosto(expressao, False)
                time.sleep(0.1)
        
        threading.Thread(target=animar, daemon=True).start()
    
    def adicionar_mensagem_chat(self, autor: str, mensagem: str):
        """Adiciona uma mensagem ao chat"""
        self.chat_texto.config(state=tk.NORMAL)
        
        # Configura cor baseada no autor
        if autor == "Ayumi":
            self.chat_texto.tag_config("ayumi", foreground="#ff6b9e")
            self.chat_texto.insert(tk.END, f"{autor}: ", "ayumi")
        else:
            self.chat_texto.tag_config("usuario", foreground="#4d9de0")
            self.chat_texto.insert(tk.END, f"{autor}: ", "usuario")
        
        self.chat_texto.insert(tk.END, f"{mensagem}\n")
        self.chat_texto.see(tk.END)
        self.chat_texto.config(state=tk.DISABLED)
    
    def salvar_historico(self):
        """Salva o histórico de conversas"""
        self.ayumi.salvar_historico()
        self.mostrar_mensagem("Histórico Salvo", "O histórico de conversas foi salvo com sucesso!")
    
    def mostrar_mensagem(self, titulo: str, mensagem: str):
        """Exibe uma mensagem de informação"""
        messagebox.showinfo(titulo, mensagem)
    
    def fechar_aplicativo(self):
        """Fecha a aplicação corretamente"""
        self.ayumi.salvar_historico()
        self.root.quit()