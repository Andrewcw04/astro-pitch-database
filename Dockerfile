#use an official lightweight Python image
FROM python:3.12-slim

#prevent Python from buffering stdout/stderr (helps logs show up in Windows terminal)
ENV PYTHONUNBUFFERED=1

#set the folder inside the container where the app will live
WORKDIR /app

#copy and install dependencies saved in requirements.txt file
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

#copy the rest of your Flask application code
COPY . .

#create a normal user so the web service does not run as root
RUN useradd --create-home appuser
USER appuser

#open port 5000 for the web service
EXPOSE 5000

#run the app with gunicorn, a production web server (flask run is only for development)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "astropitch:app"]
