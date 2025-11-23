"""
Database manager for storing trading data
"""

import asyncio
from typing import Dict, List, Optional
from datetime import datetime
import logging

try:
    from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, JSON, Boolean
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
    SQLALCHEMY_AVAILABLE = True
    Base = declarative_base()
except ImportError:
    SQLALCHEMY_AVAILABLE = False
    logging.warning("SQLAlchemy not installed. Database functionality will be limited.")
    Base = None


if SQLALCHEMY_AVAILABLE:
    class Trade(Base):
        """Trade execution record"""
        __tablename__ = 'trades'

        id = Column(Integer, primary_key=True)
        timestamp = Column(DateTime, default=datetime.utcnow)
        symbol = Column(String(20), nullable=False)
        side = Column(String(10), nullable=False)  # buy/sell
        order_type = Column(String(20))  # market/limit
        size = Column(Float, nullable=False)
        price = Column(Float, nullable=False)
        status = Column(String(20), nullable=False)  # filled/cancelled/failed
        order_id = Column(String(100))
        confidence = Column(Float)
        indicators = Column(JSON)
        pnl = Column(Float)
        notes = Column(String(500))


    class Metric(Base):
        """System metrics record"""
        __tablename__ = 'metrics'

        id = Column(Integer, primary_key=True)
        timestamp = Column(DateTime, default=datetime.utcnow)
        portfolio_value = Column(Float)
        daily_pnl = Column(Float)
        daily_pnl_percentage = Column(Float)
        open_positions = Column(Integer)
        win_rate = Column(Float)
        total_trades = Column(Integer)
        metrics_data = Column(JSON)


    class Position(Base):
        """Open positions"""
        __tablename__ = 'positions'

        id = Column(Integer, primary_key=True)
        symbol = Column(String(20), nullable=False)
        side = Column(String(10), nullable=False)
        entry_time = Column(DateTime, default=datetime.utcnow)
        entry_price = Column(Float, nullable=False)
        size = Column(Float, nullable=False)
        stop_loss = Column(Float)
        take_profit = Column(Float)
        current_price = Column(Float)
        unrealized_pnl = Column(Float)
        is_open = Column(Boolean, default=True)


class DatabaseManager:
    """
    Database manager for trading system data persistence
    """

    def __init__(self, config: Dict):
        """
        Initialize database manager

        Args:
            config: Database configuration
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.engine = None
        self.Session = None

        if not SQLALCHEMY_AVAILABLE:
            self.logger.warning("SQLAlchemy not available. Using mock database.")
            self.mock_mode = True
        else:
            self.mock_mode = False
            self.initialize_database()

    def initialize_database(self):
        """Initialize database connection and create tables"""
        if self.mock_mode:
            return

        try:
            db_type = self.config.get('type', 'postgresql')
            host = self.config.get('host', 'localhost')
            port = self.config.get('port', 5432)
            database = self.config.get('name', 'trading_db')
            user = self.config.get('user', 'postgres')
            password = self.config.get('password', '')

            # Create connection string
            if db_type == 'postgresql':
                connection_string = (
                    f"postgresql://{user}:{password}@{host}:{port}/{database}"
                )
            elif db_type == 'sqlite':
                connection_string = f"sqlite:///{database}.db"
            else:
                raise ValueError(f"Unsupported database type: {db_type}")

            # Create engine
            self.engine = create_engine(
                connection_string,
                echo=False,
                pool_pre_ping=True
            )

            # Create session maker
            self.Session = sessionmaker(bind=self.engine)

            # Create all tables
            Base.metadata.create_all(self.engine)

            self.logger.info("Database initialized successfully")

        except Exception as e:
            self.logger.error(f"Failed to initialize database: {str(e)}")
            self.mock_mode = True

    async def insert_trade(self, trade_data: Dict):
        """
        Insert trade record

        Args:
            trade_data: Trade details
        """
        if self.mock_mode:
            self.logger.info(f"Mock: Insert trade {trade_data}")
            return

        try:
            session = self.Session()

            trade = Trade(
                timestamp=datetime.fromisoformat(trade_data.get('timestamp', datetime.now().isoformat())),
                symbol=trade_data.get('symbol'),
                side=trade_data.get('side'),
                order_type=trade_data.get('order_type', 'market'),
                size=trade_data.get('size', 0),
                price=trade_data.get('price', 0),
                status=trade_data.get('status', 'unknown'),
                order_id=trade_data.get('order_id'),
                confidence=trade_data.get('confidence'),
                pnl=trade_data.get('pnl')
            )

            session.add(trade)
            session.commit()
            session.close()

            self.logger.debug(f"Trade inserted: {trade_data.get('order_id')}")

        except Exception as e:
            self.logger.error(f"Error inserting trade: {str(e)}")

    async def insert_metrics(self, metrics_data: Dict):
        """
        Insert system metrics

        Args:
            metrics_data: Metrics data
        """
        if self.mock_mode:
            self.logger.debug(f"Mock: Insert metrics")
            return

        try:
            session = self.Session()

            portfolio = metrics_data.get('portfolio', {})

            metric = Metric(
                timestamp=metrics_data.get('timestamp', datetime.now()),
                portfolio_value=portfolio.get('portfolio_value'),
                daily_pnl=portfolio.get('daily_pnl'),
                daily_pnl_percentage=portfolio.get('daily_pnl_percentage'),
                open_positions=portfolio.get('open_positions'),
                metrics_data=metrics_data
            )

            session.add(metric)
            session.commit()
            session.close()

        except Exception as e:
            self.logger.error(f"Error inserting metrics: {str(e)}")

    async def update_position(self, position_data: Dict):
        """
        Update or insert position

        Args:
            position_data: Position details
        """
        if self.mock_mode:
            return

        try:
            session = self.Session()

            # Try to find existing position
            symbol = position_data.get('symbol')
            existing = session.query(Position).filter_by(
                symbol=symbol,
                is_open=True
            ).first()

            if existing:
                # Update existing position
                existing.current_price = position_data.get('current_price')
                existing.unrealized_pnl = position_data.get('unrealized_pnl')
            else:
                # Create new position
                position = Position(
                    symbol=symbol,
                    side=position_data.get('side'),
                    entry_price=position_data.get('entry_price'),
                    size=position_data.get('size'),
                    stop_loss=position_data.get('stop_loss'),
                    take_profit=position_data.get('take_profit')
                )
                session.add(position)

            session.commit()
            session.close()

        except Exception as e:
            self.logger.error(f"Error updating position: {str(e)}")

    async def close_position(self, symbol: str, exit_price: float, pnl: float):
        """
        Close a position

        Args:
            symbol: Symbol to close
            exit_price: Exit price
            pnl: Realized PnL
        """
        if self.mock_mode:
            return

        try:
            session = self.Session()

            position = session.query(Position).filter_by(
                symbol=symbol,
                is_open=True
            ).first()

            if position:
                position.is_open = False
                position.current_price = exit_price
                position.unrealized_pnl = pnl

            session.commit()
            session.close()

        except Exception as e:
            self.logger.error(f"Error closing position: {str(e)}")

    async def get_trade_history(self, limit: int = 100) -> List[Dict]:
        """
        Get recent trade history

        Args:
            limit: Number of records to retrieve

        Returns:
            List of trade records
        """
        if self.mock_mode:
            return []

        try:
            session = self.Session()

            trades = session.query(Trade).order_by(
                Trade.timestamp.desc()
            ).limit(limit).all()

            result = [
                {
                    'timestamp': t.timestamp,
                    'symbol': t.symbol,
                    'side': t.side,
                    'size': t.size,
                    'price': t.price,
                    'status': t.status,
                    'pnl': t.pnl
                }
                for t in trades
            ]

            session.close()
            return result

        except Exception as e:
            self.logger.error(f"Error getting trade history: {str(e)}")
            return []

    async def get_open_positions(self) -> List[Dict]:
        """
        Get all open positions

        Returns:
            List of open positions
        """
        if self.mock_mode:
            return []

        try:
            session = self.Session()

            positions = session.query(Position).filter_by(is_open=True).all()

            result = [
                {
                    'symbol': p.symbol,
                    'side': p.side,
                    'entry_price': p.entry_price,
                    'size': p.size,
                    'stop_loss': p.stop_loss,
                    'take_profit': p.take_profit,
                    'current_price': p.current_price,
                    'unrealized_pnl': p.unrealized_pnl
                }
                for p in positions
            ]

            session.close()
            return result

        except Exception as e:
            self.logger.error(f"Error getting open positions: {str(e)}")
            return []

    async def save_final_state(self, state: Dict):
        """
        Save final system state

        Args:
            state: System state to save
        """
        if self.mock_mode:
            self.logger.info(f"Mock: Save final state")
            return

        await self.insert_metrics({
            'timestamp': datetime.now(),
            'portfolio': state.get('portfolio', {}),
            'final_state': True
        })

    async def close(self):
        """Close database connections"""
        if not self.mock_mode and self.engine:
            self.engine.dispose()
            self.logger.info("Database connections closed")
