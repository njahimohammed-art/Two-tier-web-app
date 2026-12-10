pipeline {
    agent any

    environment {
        DOCKER_IMAGE = "two-tier-app"
        DOCKER_TAG   = "${BUILD_NUMBER}"
        PROJECT_DIR  = "${WORKSPACE}"
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Fetching code from GitHub...'
                checkout scm
            }
        }

        stage('Verify Project Structure') {
            steps {
                echo 'Verifying essential files...'
                sh '''
                    test -f app/app.py || (echo "app/app.py does not exist" && exit 1)
                    test -f docker/Dockerfile || (echo "docker/Dockerfile does not exist" && exit 1)
                    test -f docker/docker-compose.yml || (echo "docker/docker-compose.yml does not exist" && exit 1)
                    echo "All files are present"
                '''
            }
        }

        stage('Lint Python') {
            steps {
                echo 'Checking Python syntax...'
                sh 'docker run --rm -v $(pwd)/app:/app -w /app python:3.11-slim python -m py_compile app.py'
            }
        }

        stage('Build Docker Image') {
            steps {
                echo 'Building Docker image...'
                sh "docker build -t ${DOCKER_IMAGE}:${DOCKER_TAG} -f docker/Dockerfile ."
                sh "docker tag ${DOCKER_IMAGE}:${DOCKER_TAG} ${DOCKER_IMAGE}:latest"
            }
        }

        stage('Deploy with Docker Compose') {
            steps {
                echo 'Deploying the application...'
                sh """
                    cd docker
                    docker compose down || true
                    docker compose up -d --build
                """
            }
        }

        stage('Health Check') {
            steps {
                echo 'Checking application health...'
                sh '''
                    echo "Waiting 15 seconds for the application to start..."
                    sleep 15
                    for i in 1 2 3 4 5; do
                        if curl -sf http://localhost:5000/health; then
                            echo "The application is running!"
                            exit 0
                        fi
                        echo "Attempt $i/5 failed, waiting 5 seconds..."
                        sleep 5
                    done
                    echo "The application is not responding"
                    cd docker && docker compose logs --tail=50 web
                    exit 1
                '''
            }
        }
    }

    post {
        success {
            echo 'Pipeline succeeded!'
        }
        failure {
            echo 'Pipeline failed.'
            sh 'cd docker && docker compose logs --tail=50 || true'
        }
        always {
            echo 'Cleaning up old images...'
            sh 'docker image prune -f || true'
        }
    }
}
