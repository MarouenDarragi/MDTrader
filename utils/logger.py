"""
Logger utility for the trading system
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional
import sys


def setup_logger(
    name: Optional[str] = None,
    log_file: str = 'logs/trading_system.log',
    level: str = 'INFO',
    max_bytes: int = 100 * 1024 * 1024,  # 100MB
    backup_count: int = 10,
    format_string: Optional[str] = None
) -> logging.Logger:
    """
    Setup and configure logger for the trading system

    Args:
        name: Logger name (None for root logger)
        log_file: Path to log file
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        max_bytes: Maximum log file size before rotation
        backup_count: Number of backup files to keep
        format_string: Custom format string

    Returns:
        Configured logger instance
    """

    # Create logger
    logger = logging.getLogger(name)

    # Set level
    log_level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(log_level)

    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()

    # Create format
    if format_string is None:
        format_string = (
            '%(asctime)s - %(name)s - %(levelname)s - '
            '[%(filename)s:%(lineno)d] - %(message)s'
        )

    formatter = logging.Formatter(
        format_string,
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler with rotation
    if log_file:
        # Ensure log directory exists
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    # Prevent propagation to root logger
    logger.propagate = False

    return logger


class TradingLogger:
    """
    Specialized logger for trading operations
    """

    def __init__(self, name: str = 'trading'):
        """
        Initialize trading logger

        Args:
            name: Logger name
        """
        self.logger = setup_logger(name)

    def trade(self, action: str, symbol: str, price: float, size: float, **kwargs):
        """
        Log trade execution

        Args:
            action: Trade action (BUY/SELL)
            symbol: Trading symbol
            price: Execution price
            size: Trade size
            **kwargs: Additional trade details
        """
        extra_info = ' '.join([f"{k}={v}" for k, v in kwargs.items()])
        self.logger.info(
            f"TRADE EXECUTED: {action} {symbol} @ {price} "
            f"Size: {size} {extra_info}"
        )

    def signal(self, symbol: str, signal_type: str, confidence: float, **kwargs):
        """
        Log trading signal

        Args:
            symbol: Trading symbol
            signal_type: Signal type (BUY/SELL/HOLD)
            confidence: Signal confidence
            **kwargs: Additional signal details
        """
        extra_info = ' '.join([f"{k}={v}" for k, v in kwargs.items()])
        self.logger.info(
            f"SIGNAL: {signal_type} {symbol} "
            f"Confidence: {confidence:.1f}% {extra_info}"
        )

    def risk_alert(self, message: str, level: str = 'warning'):
        """
        Log risk management alert

        Args:
            message: Alert message
            level: Alert level (info/warning/error)
        """
        log_method = getattr(self.logger, level.lower(), self.logger.warning)
        log_method(f"RISK ALERT: {message}")

    def performance(self, metrics: dict):
        """
        Log performance metrics

        Args:
            metrics: Performance metrics dictionary
        """
        metrics_str = ' | '.join([f"{k}: {v}" for k, v in metrics.items()])
        self.logger.info(f"PERFORMANCE: {metrics_str}")

    def error(self, message: str, exception: Optional[Exception] = None):
        """
        Log error with optional exception

        Args:
            message: Error message
            exception: Optional exception object
        """
        if exception:
            self.logger.error(f"{message}: {str(exception)}", exc_info=True)
        else:
            self.logger.error(message)

    def debug(self, message: str):
        """Log debug message"""
        self.logger.debug(message)

    def info(self, message: str):
        """Log info message"""
        self.logger.info(message)

    def warning(self, message: str):
        """Log warning message"""
        self.logger.warning(message)
