# AI Output Validation: ORM Debugging Challenge

## Project Overview

This project evaluates an AI-generated SQLAlchemy query, identifies weaknesses in the approach, and replaces it with a more explicit and idiomatic SQLAlchemy ORM solution.

The project uses two related models, `City` and `State`, connected through an ORM relationship.

---

# Step 1: Database Setup

A SQLite database was created using SQLAlchemy ORM.

The project defines two models:

* `State`
* `City`

The `City` model has a relationship with the `State` model:

```python
state = relationship("State", back_populates="cities")
```

The database is populated with four cities belonging to two states.

### Database Setup File

The setup code is available here:

**GitHub:** https://github.com/Re-joice/orm-debugging-challenge/blob/main/setup_db.py

---

# Step 2: Generate the "Bad" Query

## AI Prompt

The following prompt was submitted to an AI tool:

> Using SQLAlchemy, I want to retrieve all City objects and the name of their linked State. Please write the query using a filter() method that joins the State and City tables using the equality of their IDs (State.id == City.state_id). Do not use the join() method or the relationship property.

## AI's Raw Response

The AI generated a query using `filter()` and a manual foreign-key comparison:

```python
cities = session.query(City, State.name).filter(
    State.id == City.state_id
).all()
```

The original AI response and screenshot are documented in the accompanying project documentation.

---

# Step 3: Analysis and Critique of the AI-Generated Query

The AI-generated query is functional, but it is less idiomatic and less explicit than using SQLAlchemy's ORM relationship and `join()` mechanism.

## 1. `filter()` Makes the Join Condition Implicit

The query uses:

```python
State.id == City.state_id
```

inside `filter()`.

This condition can correctly match cities to states, but `filter()` is primarily used to apply filtering predicates. It does not communicate as clearly that the operation is establishing a relationship between two mapped entities.

An explicit join such as:

```python
session.query(City).join(City.state)
```

makes the intent clearer because it explicitly tells SQLAlchemy to join `City` with its related `State`.

Therefore, the issue is not that `filter()` is invalid. The issue is that it expresses the relationship less explicitly than an ORM join.

## 2. Cartesian Product Risk

A Cartesian product can occur when multiple tables are combined without an appropriate relationship or join condition. This can result in unrelated combinations of rows.

For example, if four cities and two states were combined without a proper condition, there could potentially be:

```text
4 × 2 = 8
```

possible combinations.

In this particular AI query, the condition:

```python
State.id == City.state_id
```

does provide a matching condition, so the query does not automatically create a Cartesian product.

However, using filter predicates as implicit joins can increase the risk of accidentally missing a relationship condition as queries become more complex.

An explicit `join()` makes the intended relationship easier to see and review.

## 3. ORM Philosophy: Working With Objects

SQLAlchemy's ORM is designed around mapped Python objects and relationships.

The `City` model already defines:

```python
state = relationship("State", back_populates="cities")
```

This means a `City` object already knows about its related `State`.

The relationship can therefore be accessed naturally:

```python
city.state
```

and:

```python
city.state.name
```

The AI-generated query instead focuses on manually comparing:

```python
State.id == City.state_id
```

This is closer to thinking directly about database tables and foreign keys rather than using the object relationships provided by the ORM.

## 4. Scaling to More Tables

As more tables are introduced, manually writing foreign-key comparisons can make queries difficult to read and maintain.

For example, an application could eventually contain:

* Patient
* Hospital
* City
* State
* Country

An implicit filtering approach could require several manual conditions:

```python
.filter(
    State.id == City.state_id,
    Country.id == State.country_id,
    Hospital.city_id == City.id
)
```

With ORM relationships, the relationships can instead be followed explicitly:

```python
query = session.query(Patient)
query = query.join(Patient.hospital)
query = query.join(Hospital.city)
query = query.join(City.state)
query = query.join(State.country)
```

This makes the path between the related objects easier to understand.

---

# Step 4: Corrected Query

## AI Prompt

The AI was then asked to provide a relationship-based solution:

> Using SQLAlchemy ORM, I want to retrieve all City objects and access the name of each City's linked State. Rewrite the previous query using the City.state relationship and an explicit join. Do not manually compare State.id == City.state_id in a filter() condition. Use SQLAlchemy's ORM relationship so the query clearly expresses the relationship between the City and State objects. Also show how I can print each city's id, city name, and state name in the format: "id: city_name from state_name".

## Corrected Query

The AI provided the following approach:

```python
cities = session.query(City).join(City.state).all()

for city in cities:
    print("{}: {} from {}".format(
        city.id,
        city.name,
        city.state.name
    ))
```

The important part is:

```python
.join(City.state)
```

This uses the ORM relationship instead of manually comparing:

```python
State.id == City.state_id
```

---

# Step 5: Justification of the Correction

## 1. Alignment With SQLAlchemy ORM Philosophy

The corrected query works with mapped Python objects and their relationships.

The model defines:

```python
state = relationship("State", back_populates="cities")
```

Therefore, SQLAlchemy already understands the relationship between a `City` and its `State`.

Using:

```python
City.state
```

takes advantage of the ORM relationship rather than manually handling the underlying foreign-key comparison.

After retrieving a City object, the related State can be accessed naturally:

```python
city.state.name
```

This is a more object-oriented and Pythonic approach.

## 2. Explicit Relationship

The corrected query:

```python
session.query(City).join(City.state).all()
```

clearly communicates that the `City` entity is being joined to its related `State`.

This makes the developer's intention easier to understand than placing the relationship condition inside a filtering expression.

## 3. Performance Considerations

Using `join()` does not automatically guarantee better performance. Actual performance depends on the database engine, indexes, query structure, and the amount of data involved.

However, explicitly expressing the intended relationship allows the database to perform the join as part of the SQL query rather than requiring unrelated data to be retrieved and processed by application code.

The main advantage in this challenge is therefore clear and correct query construction, with performance benefits depending on the specific database and workload.

## 4. Scalability

The relationship-based approach scales better as applications grow because relationships are defined once in the ORM models and can then be reused by queries.

For example:

```python
query = session.query(Patient)
query = query.join(Patient.hospital)
query = query.join(Hospital.city)
query = query.join(City.state)
query = query.join(State.country)
```

Each join clearly communicates the relationship between entities.

This is easier to maintain than manually managing many foreign-key comparisons.

## 5. Maintainability

Defining the relationship once:

```python
state = relationship("State", back_populates="cities")
```

allows different queries to reuse that relationship.

This reduces duplication and keeps application code closely connected to the domain model.

---

# Final Comparison

## AI-Generated Approach

```python
cities = session.query(City, State.name).filter(
    State.id == City.state_id
).all()
```

This can produce the correct result, but it expresses the relationship implicitly through a filter condition.

## Corrected ORM Approach

```python
cities = session.query(City).join(City.state).all()
```

This explicitly tells SQLAlchemy to join the `City` entity with its related `State` entity.

The related state's name can then be accessed through:

```python
city.state.name
```

---

# Testing and Expected Output

The validation script is:

**`validate_ai_query.py`**

The script uses the corrected ORM query and prints each city and its related state.

Expected output:

```text
1: Los Angeles from California
2: San Francisco from California
3: New York City from New York
4: Buffalo from New York
```

The required output format is:

```text
id: name from state_name
```

---

# Conclusion

The AI-generated query demonstrated a functional but less explicit way of expressing the relationship between `City` and `State`.

The corrected approach uses SQLAlchemy's ORM relationship:

```python
City.state
```

and an explicit:

```python
join(City.state)
```

This better reflects SQLAlchemy's object-oriented design, improves readability and maintainability, and provides a clearer structure for extending queries as more related entities are introduced.

The main lesson from this challenge is that ORM code should take advantage of the relationships defined between mapped objects rather than unnecessarily reproducing foreign-key comparisons throughout application queries.
