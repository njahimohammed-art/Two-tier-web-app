pipeline {
    agent any

    environment {
        DOCKER_IMAGE = "two-tier-app"
        DOCKER_TAG = "${BUILD_NUMBER}"
        COMPOSE_DIR = "docker"
    }

    stages {
        stage('Checkout'){
            steps {
                echo 'bringing code from github'
                checkout scm
            }
        }
        stage('lint & Test') {
            steps {
                echo 'checking code quality and running tests'
                sh 'docker run --rm -v $(pwd)/app:/app -w /app python:3.11-slim python -m py_compile app.py'
            }
        }
        stage('Build Docker Image') {
            steps {
                echo 'building docker image'
                sh "docker build -t ${DOCKER_IMAGE}:${DOCKER_TAG} -f docker/Dockerfile ."
                sh "docker tag ${DOCKER_IMAGE}:${DOCKER_TAG} ${DOCKER_IMAGE}:latest"
            }
        }
        stage('Deploy with compose'){
            steps {
                echo 'deploying'
                sh """
                    cd ${COMPOSE_DIR}
                    docker compose down || true
                    docker compose up -d --build
                """
            }
        }
        stage('Health Check'){
            steps {
                echo 'checking health of the application'
                sh '''
                    sleep 10
                    curl -f http://localhost:5000/health || (docker compose -f docker/docker-compose.yml logs web && exit 1)
                '''
            }
        }
    }
    post {
        success {
            echo 'pipeline completed successfully!'
        }
        failure {
            echo 'pipeline failed!'
            sh 'docker compose -f docker/docker-compose.yml logs --tail=50 || true'
        }
        always {
            echo 'cleaning up'
            sh 'docker image prune -f || true'
        }
    }
}