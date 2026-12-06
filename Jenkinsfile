pipeline {
    agent any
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
        stage('Deploy (CD)') {
            when { branch 'main' }
            steps {
                bat 'powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File scripts\\deploy.ps1'
            }
        }
    }
    post {
        always {
            junit testResults: 'reports/results.xml', allowEmptyResults: true
        }
    }
}
