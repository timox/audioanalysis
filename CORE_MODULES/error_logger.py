#!/usr/bin/env python3
"""
Système de logging d'erreurs pour l'analyseur audio
Centralise la gestion des logs et erreurs
"""

import logging
import traceback
from datetime import datetime
from pathlib import Path

class AudioAnalysisLogger:
    """Logger centralisé pour l'analyse audio"""
    
    def __init__(self, log_dir="logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Configuration du logger principal
        self.logger = logging.getLogger('audio_analysis')
        self.logger.setLevel(logging.WARNING)  # Seulement warnings et erreurs
        
        # Éviter les doublons si déjà configuré
        if not self.logger.handlers:
            self._setup_handlers()
    
    def _setup_handlers(self):
        """Configure les handlers de logging"""
        
        # Handler pour fichier d'erreurs
        error_file = self.log_dir / f"errors_{datetime.now().strftime('%Y%m%d')}.log"
        error_handler = logging.FileHandler(error_file)
        error_handler.setLevel(logging.ERROR)
        error_format = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(module)s:%(lineno)d - %(message)s'
        )
        error_handler.setFormatter(error_format)
        
        # Handler pour info général (désactivé pour éviter spam)
        # debug_file = self.log_dir / f"debug_{datetime.now().strftime('%Y%m%d')}.log"
        # debug_handler = logging.FileHandler(debug_file)
        # debug_handler.setLevel(logging.DEBUG)
        # debug_format = logging.Formatter(
        #     '%(asctime)s - %(levelname)s - %(message)s'
        # )
        # debug_handler.setFormatter(debug_format)
        
        # Handler console (warnings et erreurs uniquement)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.WARNING)
        console_format = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_format)
        
        # Ajout des handlers
        self.logger.addHandler(error_handler)
        # self.logger.addHandler(debug_handler)  # Désactivé
        self.logger.addHandler(console_handler)
    
    def log_error(self, message, exception=None, context=None):
        """Log une erreur avec contexte"""
        
        error_msg = f"{message}"
        if context:
            error_msg += f" | Context: {context}"
        
        if exception:
            error_msg += f" | Exception: {str(exception)}"
            self.logger.error(error_msg)
            self.logger.error(f"Traceback: {traceback.format_exc()}")
        else:
            self.logger.error(error_msg)
    
    def log_warning(self, message, context=None):
        """Log un avertissement"""
        warn_msg = message
        if context:
            warn_msg += f" | Context: {context}"
        self.logger.warning(warn_msg)
    
    def log_info(self, message, context=None):
        """Log une information"""
        info_msg = message
        if context:
            info_msg += f" | Context: {context}"
        self.logger.info(info_msg)
    
    def log_debug(self, message, context=None):
        """Log pour debug"""
        debug_msg = message
        if context:
            debug_msg += f" | Context: {context}"
        self.logger.debug(debug_msg)
    
    def log_analysis_start(self, analysis_type, files):
        """Log le début d'une analyse"""
        self.log_info(f"Starting {analysis_type}", {
            'files': [str(f) for f in files] if isinstance(files, list) else str(files),
            'timestamp': datetime.now().isoformat()
        })
    
    def log_analysis_end(self, analysis_type, success=True, results=None):
        """Log la fin d'une analyse"""
        status = "SUCCESS" if success else "FAILED"
        context = {'status': status, 'timestamp': datetime.now().isoformat()}
        if results:
            context['results_summary'] = str(results)[:200]  # Limité à 200 chars
        
        if success:
            self.log_info(f"Completed {analysis_type}", context)
        else:
            self.log_error(f"Failed {analysis_type}", context=context)

# Instance globale
_logger_instance = None

def get_logger():
    """Obtient l'instance globale du logger"""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = AudioAnalysisLogger()
    return _logger_instance

# Fonctions de convenance
def log_error(message, exception=None, context=None):
    get_logger().log_error(message, exception, context)

def log_warning(message, context=None):
    get_logger().log_warning(message, context)

def log_info(message, context=None):
    get_logger().log_info(message, context)

def log_debug(message, context=None):
    get_logger().log_debug(message, context)

def log_analysis_start(analysis_type, files):
    get_logger().log_analysis_start(analysis_type, files)

def log_analysis_end(analysis_type, success=True, results=None):
    get_logger().log_analysis_end(analysis_type, success, results)

if __name__ == "__main__":
    # Test du système de logging
    print("🧪 Test du système de logging")
    
    log_info("Test du logging - info")
    log_warning("Test du logging - warning")
    log_debug("Test du logging - debug")
    
    try:
        raise ValueError("Erreur de test")
    except Exception as e:
        log_error("Erreur de test capturée", e, {"test": "logging_system"})
    
    log_analysis_start("test_analysis", ["file1.wav", "file2.wav"])
    log_analysis_end("test_analysis", success=True, results="Score: 0.85")
    
    print(f"✅ Logs créés dans le dossier 'logs/'")
    print("📁 Fichiers créés:")
    log_dir = Path("logs")
    if log_dir.exists():
        for log_file in log_dir.glob("*.log"):
            print(f"  - {log_file.name}")