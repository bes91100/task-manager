pipeline {
    agent any
    
      environment {
        DOCKER_IMAGE = "bes91100/task-manager"
        DOCKER_TAG = "latest"
        DOCKER_CREDENTIALS_ID = "docker-hub-credentials-new"
    }

    options {
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                bat 'if exist reports rmdir /s /q reports'
                echo "Branch: ${env.BRANCH_NAME}"
            }
        }

        stage('Install dependencies') {
            steps {
                bat 'python -m venv .ci-venv'
                bat '.ci-venv\\Scripts\\python.exe -m pip install -r requirements.txt'
            }
        }

        stage('Run tests') {
            steps {
                bat '.ci-venv\\Scripts\\python.exe -m pytest tests/ --junitxml=reports/results.xml -v'
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    echo "Сборка Docker-образа ${DOCKER_IMAGE}:${DOCKER_TAG}..."
                    bat "docker build -t ${DOCKER_IMAGE}:${DOCKER_TAG} ."
                }
            }
        }

        stage('Clean up old containers') {
            steps {
                script {
                    // Пытаемся удалить контейнеры, но не падаем с ошибкой, если их нет
                    bat "docker rm -f fastapi-app || exit 0"
                    bat "docker rm -f nginx-proxy || exit 0"
                }
            }
        }

        stage('Deploy (CD)') {
            when { branch 'main' }
            steps {
                script {
                    echo "Запуск контейнеров через docker compose..."
                    bat "docker compose up -d --build"
                    
                    sleep 5
                }
            }
        }

        stage('Push to Docker Hub') {
            when { branch 'main' }
            steps {
                script {
                    withCredentials([
                        usernamePassword(
                            credentialsId: env.DOCKER_CREDENTIALS_ID,
                            usernameVariable: 'DOCKER_USER',
                            passwordVariable: 'DOCKER_PASS'
                        )
                    ]) {
                        powershell '''
                            Write-Host "Docker username: $env:DOCKER_USER"
                            Write-Host "Token length: $($env:DOCKER_PASS.Length)"

                            if ([string]::IsNullOrWhiteSpace($env:DOCKER_PASS)) {
                                throw "Docker token is empty"
                            }

                            $token = $env:DOCKER_PASS.Trim()

                            # временно для отладки: выводим токен
                            Write-Host "DEBUG: Token value: [$token]"

                            docker logout

                            $token | docker login -u $env:DOCKER_USER --password-stdin

                            if ($LASTEXITCODE -ne 0) {
                                exit $LASTEXITCODE
                            }
                        '''

                        bat "docker push ${DOCKER_IMAGE}:${DOCKER_TAG}"
                    }
                }
            }
        }

        stage('Stop Containers') {
            steps {
                script {
                    echo "Остановка контейнеров..."
                    bat "docker compose down"
                }
            }
        }
    }

    post {
        always {
            junit testResults: 'reports/results.xml', allowEmptyResults: true
            
            bat "docker image prune -f || exit 0"
        }
    }
}