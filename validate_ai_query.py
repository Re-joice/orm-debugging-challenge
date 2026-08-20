from sqlalchemy import create_engine
from sqlalchemy.orm import relationship, declarative_base, sessionmaker
from sqlalchemy import Column, Integer, String, ForeignKey


Base = declarative_base()


class State(Base):
    __tablename__ = "states"

    id = Column(Integer, primary_key=True)
    name = Column(String(50))
    cities = relationship("City", back_populates="state")


class City(Base):
    __tablename__ = "cities"

    id = Column(Integer, primary_key=True)
    name = Column(String(50))
    state_id = Column(Integer, ForeignKey("states.id"))
    state = relationship("State", back_populates="cities")


def validate_ai_query(username, password, db_name):
    """Retrieve all cities and their related states."""
    engine = create_engine(f"sqlite:///{db_name}")
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        cities = session.query(City).join(City.state).all()

        for city in cities:
            print(
                "{}: {} from {}".format(
                    city.id,
                    city.name,
                    city.state.name
                )
            )
    finally:
        session.close()
