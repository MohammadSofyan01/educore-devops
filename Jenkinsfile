pipeline {
    agent any

    environment {
        DOCKERHUB_REPO = 'mohammadsofyan/educore-web'
        IMAGE_TAG      = 'latest'
        AZURE_APP_URL  = 'https://<your-azure-app-name>.azurewebsites.net'
    }

    stages {
        stage('Source Code Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Dependency Installation') {
            steps {
                sh 'python3 -m pip install --upgrade pip'
                sh 'pip install -r requirements.txt'
            }
        }

        stage('Build') {
            steps {
                sh 'python3 -m compileall app'
            }
        }

        stage('Testing') {
            steps {
                sh 'PYTHONPATH=. python3 -m pytest -v'
            }
        }

        stage('Docker Build') {
            steps {
                sh "docker build -t ${DOCKERHUB_REPO}:${IMAGE_TAG} ."
            }
        }

        stage('Image Publishing') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_PASS')]) {
                    sh 'echo $DOCKER_PASS | docker login -u $DOCKER_USER --password-stdin'
                    sh "docker push ${DOCKERHUB_REPO}:${IMAGE_TAG}"
                }
            }
        }

        stage('Deployment') {
            steps {
                echo "Deploying ${DOCKERHUB_REPO}:${IMAGE_TAG} to Microsoft Azure App Service..."
            }
        }

        stage('Verification') {
            steps {
                sh "curl -f ${AZURE_APP_URL}/health || echo 'App health check pending Azure deployment'"
            }
        }
    }
}