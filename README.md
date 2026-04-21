
## Project Description

This project collects historical weather data from Meteo Open AI to provide valuable insights about rain, humidity, temperature, snow, and other conditions for farmers at each location using Metabase for visualization. We also use a dataset to extract optimal temperature, humidity, and rainfall conditions for different types of crops.

Using weather forecast data, the system informs farmers about upcoming adverse weather conditions and delivers specific instructions tailored to their crops to help them prepare and protect their yields.

## Data & Environment Setup

1. **Add the Dataset**  
   Place your crop cultivation dataset inside the following folder: scripts/data


> Ensure the dataset file is named correctly and matches the expectations of the DAGs and scripts.

2. **Start the Database Container**  
Navigate to the `database_container` folder and run the following command to create and start the database container:

```bash
docker compose up
```


3. **Configure Airflow Docker Compose**

In your Airflow `docker-compose.yml` file, add the following volume mounts under the Airflow service to include your plugins and scripts:

```yaml
volumes:
  - ${AIRFLOW_PROJ_DIR:-.}/plugins:/opt/airflow/plugins
  - ${AIRFLOW_PROJ_DIR:-.}/scripts:/opt/airflow/scripts
```
add files scripts and dags in airflow

4. **Start Airflow Services**

Run the following command in the directory containing your Airflow `docker-compose.yml` to start Airflow and its components:

```bash
docker compose up
```
5. **Start Metabase**

Navigate to your Metabase folder (where the Metabase `docker-compose.yml` is located) and run:

```bash
docker compose up
```
6. **Ensure All Containers Are on the Same Docker Network**

To enable communication between Airflow, the database container, and Metabase, make sure all containers are connected to the same Docker network.

You can create a custom Docker network by running:

```bash
docker network create my-network
```
7. Create Database Connection in Airflow UI

1. Open the Airflow web UI at [http://localhost:8080](http://localhost:8080).  
2. Log in with your credentials (default: `airflow` / `airflow`).  
3. In the top menu, go to **Admin** > **Connections**.  
4. Click the **“+”** button to add a new connection.  

Fill out the form as follows:  
- **Conn Id**: `my_postgres_db` (same as dags)
- **Conn Type**: `Postgres`  
- **Host**: Use the database container name     
- **Login**:  database username  
- **Password**:  database password  
- **Port**: 5432 

## Technologies Used

- Apache Airflow (running on Docker)  
- PostgreSQL  
- Python  
- Docker  
- Remote Server (DigitalOcean)


