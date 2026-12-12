pipeline {
    agent any
    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
    }
    environment {
        DOCKER = 'C:/Program Files/Docker/Docker/resources/bin/docker.exe'
        IMAGE_NAME = 'bes91100/task-manager'
        IMAGE_TAG = "${env.BUILD_NUMBER}"
        DOCKER_BUILDKIT = '1'
        COMPOSE_PROJECT_NAME = 'task-manager'
    }
    stages {
        stage('Checkout') {
            steps {
                checkout scm
                bat 'if exist reports rmdir /s /q reports'
                echo "Branch: ${env.BRANCH_NAME}"
            }
        }
        stage('Setup') {
            steps { bat 'scripts/setup.bat' }
        }
        stage('Test') {
            steps { bat 'scripts/test.bat' }
            post {
                always { junit 'reports/results.xml' }
            }
        }
        stage('Build image') {
            when { branch 'main' }
            steps { bat 'scripts/build.bat' }
        }
        stage('Push to Docker Hub') {
            when { branch 'main' }
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DOCKERHUB_USER',
                    passwordVariable: 'DOCKERHUB_PASS'
                )]) {
                    bat '@.ci-venv\\Scripts\\python.exe scripts/push.py'
                }
            }
        }
        stage('Deploy') {
            when {
                branch 'main'
            }
            steps {
                bat '''
                    @echo off
                    docker stop fastapi-app 2>nul
                    docker stop nginx-proxy 2>nul

                    docker rm fastapi-app 2>nul
                    docker rm nginx-proxy 2>nul

                    exit /b 0
                '''

                bat 'scripts/deploy.bat'
            }
        }
    }
    post {
        success { echo "Pipeline finished OK for branch ${env.BRANCH_NAME}" }
        failure { echo "Pipeline failed for branch ${env.BRANCH_NAME}" }
    }
}
