# Google Calendar Django

Basic Google Calendar Integration in Python-Django

--------------------

Setting up Google Calendar API credentials for your Python project involves a few key steps within the Google Cloud Platform (GCP). This guide will walk you through the process of creating a GCP project, enabling the Google Calendar API, and generating the necessary OAuth 2.0 credentials.

### Step 1:
Accessing the [**Google Cloud Console**](https://console.cloud.google.com/) first, you'll need to log into the Google Cloud Console. This is the central hub for managing all your Google Cloud projects and services.
Navigate to the Google Cloud Console.

Log in with your Google account.

### Step 2:
Creating a GCP Project If you don't already have a project, you'll need to create one to house your Calendar API service and credentials.
On the top-left of the console, click on the project dropdown and select **New Project**
Give your project a descriptive name and choose an organization and location if applicable.

Click **Create**

### Step 3:
Enabling the Google Calendar API Once your project is created, you must enable the Google Calendar API for your project. This allows your application to interact with Google Calendar.
In the search bar at the top of the console, type **Google Calendar API** and select it from the results.

Click on the "Enable" button. This will activate the service for your project.

### Step 4:
Creating OAuth 2.0 Client IDs Now, you'll create the credentials your Python script will use to authenticate with Google's servers.
In the Google Calendar API dashboard, navigate to the **Credentials** section in the left-hand menu.

Click on **CREATE CREDENTIALS** and select **OAuth client ID.**
You may first be prompted to configure your OAuth consent screen. This is what users will see when they authorize your application.

Set the User Type to **External** Provide an App name, your User support email, and your Developer contact information.

Click ```Save and Continue``` You can leave the Scopes and Test users sections blank for now, as you'll be handling scopes in your code.

Return to the **Credentials** page.

Now, click on "CREATE CREDENTIALS" again and select "OAuth client ID."
For the Application type, choose **Web app** and add callback under **Authorized redirect URIs**

Callback URL: ```http://localhost:8000/api/calendar-service/callback/```

Give your client ID a descriptive name and click **Create**

### Step 5:
Downloading the Credentials JSON File After creating the OAuth client ID, you'll be presented with your client ID and client secret. You'll need to download this information as a JSON file.
On the credentials screen, you'll see a list of your OAuth 2.0 Client IDs.

Click the download icon next to the client ID you just created.

Set this JSON in environment variable to be used by python code under **GCP_CONFIG**
Your Python code will use this file to handle the OAuth flow, prompting you to authorize the application and then storing the necessary tokens to make API calls.

Reference Links from GCP
- [Google Cloud Console](https://console.cloud.google.com/)
- [Google Calendar API Documentation](https://developers.google.com/workspace/calendar/api/guides/overview)
---------------
Python Quickstart for the Google Calendar API



[![Built with Cookiecutter Django](https://img.shields.io/badge/built%20with-Cookiecutter%20Django-ff69b4.svg?logo=cookiecutter)](https://github.com/cookiecutter/cookiecutter-django/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

License: MIT

## Settings

Moved to [settings](https://cookiecutter-django.readthedocs.io/en/latest/1-getting-started/settings.html).

## Basic Commands

This guide provides the necessary steps to set up and start a Dockerized Django project.

## Prerequisites

Before you start, make sure you have the following installed:

- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)

## Project Setup

### 1. Clone the Repository

First, clone the repository to your local machine:


        $ git clone https://github.com/omkarmore2008/google_calendar_django.git
        $ cd google_calendar_django
        $ git checkout main

### 2. setting up environment variable
        Set GCP configs and database enviornemnt variables.

### 3. Build and Start the Containers

        $ sudo docker compose -f docker-compose.local.yml build # Build the containers
        $ sudo docker compose -f docker-compose.local.yml up -d # Run the containers

Access Swagger API documentation once the server is running, open your browser and visit:
`http://127.0.0.1:8000/api/docs`

Access documentation once the server is running, open your browser and visit:
`http://127.0.0.1:8000/api/redocs`

### 4. Bash to djago contianer and apply migrations
        $ docker exec -it google_calendar_django_local_django bash
        $ python manage.py makemigrations
        $ python manage.py migrate

### 5. Setting Up Your Users

- To create a **normal user account**, just go to Sign Up and fill out the form. Once you submit it, you'll see a "Verify Your E-mail Address" page. Go to your console to see a simulated email verification message. Copy the link into your browser. Now the user's email should be verified and ready to go.

- To create a **superuser account**, use this command:

      $ python manage.py createsuperuser

For convenience, you can keep your normal user logged in on Chrome and your superuser logged in on Firefox (or similar), so that you can see how the site behaves for both kinds of users.

### Type checks

Running type checks with mypy:

    $ mypy evzin_back_end

### Test coverage

To run the tests, check your test coverage, and generate an HTML coverage report:

    $ coverage run -m pytest
    $ coverage html
    $ open htmlcov/index.html

#### Running tests with pytest

    $ pytest

### Live reloading and Sass CSS compilation

Moved to [Live reloading and SASS compilation](https://cookiecutter-django.readthedocs.io/en/latest/developing-locally.html#sass-compilation-live-reloading).

## Deployment

The following details how to deploy this application.

### Docker

See detailed [cookiecutter-django Docker documentation](http://cookiecutter-django.readthedocs.io/en/latest/deployment-with-docker.html).
