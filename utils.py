import json
import os
from typing import Dict, Any

def carregar_json(caminho: str, padrao: Any = None) -> Dict:
    """Carrega um arquivo JSON ou retorna o valor padrão se não existir"""
    try:
        if os.path.exists(caminho):
            with open(caminho, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"Erro ao carregar {caminho}: {e}")
    
    return padrao if padrao is not None else {}

def salvar_json(caminho: str, dados: Dict) -> bool:
    """Salva um dicionário em um arquivo JSON"""
    try:
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, 'w', encoding='utf-8') as f:
            json.dump(dados, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Erro ao salvar {caminho}: {e}")
        return False