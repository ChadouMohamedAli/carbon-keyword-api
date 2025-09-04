# Carbon Keyword API

A FastAPI service for searching keywords within a MySQL database.

---
## Prerequisites

- **Python 3.11+**
- **pip** (Python package manager)
- **MySQL Server** (Running and accessible)

---
## Installation

### 1. Get the Project Code
Obtain the project files and navigate to the project directory in your terminal.

### 2. Create and Activate Virtual Environment
```bash
  # Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate

```

### 3. Install Dependencies

````bash
  pip install -r requirements.txt
````

### 4. Environment Configuration
Create a `.env` file in the project root with following content:

````ini
# Database Configuration
DB_HOST=your_database_host
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_NAME=your_database_name

# Server Configuration (Optional)
HOST=127.0.0.1
PORT=9000
````
Replace the values with your actual database credentials.

---
## Running the API
Start the server with this command:

````bash
  python .\main.py
````
The API will be available at: `http://127.0.0.1:9000`

---
## API Documentation
Once running, interactive documentation is available:

- Swagger UI: http://127.0.0.1:9000/docs
- ReDoc: http://127.0.0.1:9000/redoc

---
## Using the API
### Endpoint `POST` `/search`

#### Request Example

````bash
  curl -X POST "http://127.0.0.1:9000/search" \
-H "Content-Type: application/json" \
-d '{"keywords": ["steel", "production"]}'
````
#### Request Body

````json
{
  "keywords": ["keyword1", "keyword2"]
}
````
#### Response Example

````json
{
  "keywords": ["steel", "production"],
  "matches": 15,
  "results": [
    { "id_co2__emission_data": 1, "data": "..." },
    { "id_co2__emission_data": 2, "data": "..." }
  ]
}
````
