
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
    }

    environment {
        IMAGE_TAG = "${env.BUILD_NUMBER}"
        PATH = "C:\\Program Files\\Kubernetes\\Minikube;C:\\Program Files\\Docker\\Docker\\resources\\bin;${env.PATH}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                bat 'if exist reports rmdir /s /q reports'
            }
        }

        stage('Check environment') {
            steps {
                bat 'whoami'
                bat 'where.exe docker'
                bat 'where.exe minikube'
                bat 'where.exe kubectl'
                bat 'docker --version'
                bat 'minikube version'
                bat 'minikube status'
                bat 'kubectl --context minikube get nodes'
            }
        }

        stage('Setup') {
            steps {
                bat 'powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup.ps1'
            }
        }

        stage('Build images') {
            when {
                branch 'lab3-kubernetes'
            }
            steps {
                bat 'powershell -NoProfile -ExecutionPolicy Bypass -File scripts/build.ps1 -Tag %IMAGE_TAG%'
            }
        }

        stage('Deploy to Kubernetes') {
            when {
                branch 'lab3-kubernetes'
            }
            steps {
                bat 'powershell -NoProfile -ExecutionPolicy Bypass -File scripts/deploy.ps1 -Tag %IMAGE_TAG%'
            }
        }

        stage('Smoke test') {
            when {
                branch 'lab3-kubernetes'
            }
            steps {
                bat 'powershell -NoProfile -ExecutionPolicy Bypass -File scripts/smoke.ps1'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true,
                  testResults: 'reports/results.xml'
        }

        failure {
            bat returnStatus: true,
                script: 'kubectl --context minikube get pods -n task-manager'
        }
    }
}
