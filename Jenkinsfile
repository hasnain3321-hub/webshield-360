pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout()
        timeout(time: 20, unit: 'MINUTES')
    }

    environment {
        APP_IMAGE = "webshield-ci:${BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Validate') {
            steps {
                sh '''
                    bash -n scripts/dast-gate.sh
                    test -s Dockerfile
                    test -s nginx/default.conf
                    test -s security/.zap-image
                '''
            }
        }

        stage('Docker Build') {
            steps {
                sh 'docker build -t "$APP_IMAGE" .'
            }
        }

        stage('DAST Security Gate') {
            steps {
                sh '''
                    bash scripts/dast-gate.sh \
                        "$APP_IMAGE" jenkins-dast
                '''
            }
        }

        stage('Release Eligibility') {
            steps {
                echo 'DAST policy passed. Release eligible.'
            }
        }
    }

    post {
        always {
            archiveArtifacts(
                artifacts: 'reports/jenkins-dast.*',
                allowEmptyArchive: true
            )

            sh '''
                docker image rm "$APP_IMAGE" \
                    >/dev/null 2>&1 || true
            '''
        }

        success {
            echo 'WebShield security pipeline passed.'
        }

        failure {
            echo 'Release blocked. Review security reports.'
        }
    }
}
