"""
Pacote Ayumi - Assistente Virtual com Personalidade

Módulos:
- main.py: Ponto de entrada da aplicação
- ayumi.py: Lógica principal da IA
- interface.py: Interface gráfica
- utils.py: Funções utilitárias
"""

from .ayumi import Ayumi
from .interface import AyumiInterface

__version__ = "2.0.0"
__author__ = "Seu Nome"
__all__ = ['Ayumi', 'AyumiInterface']