
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
    }

    environment {
        IMAGE_TAG = "${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                bat 'if exist reports rmdir /s /q reports'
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
