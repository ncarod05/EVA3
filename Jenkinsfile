pipeline {
    agent any

    environment {
        IMAGE_NAME = "securedev-app"
        CONTAINER_NAME = "securedev-app"
    }

    stages {
        stage('1. Auditoría de Dependencias (pip-audit)') {
            steps {
                sh '''
                    docker run --rm -v "$PWD:/app" -w /app python:3.11-slim \
                    sh -c "pip install -q pip-audit && pip-audit -r requirements.txt"
                '''
            }
        }

        stage('2. Revisión Estática de Código (Bandit SAST)') {
            steps {
                sh '''
                    docker run --rm -v "$PWD:/app" -w /app python:3.11-slim \
                    sh -c "pip install -q bandit && bandit -r app.py"
                '''
            }
        }

        stage('3. Construcción (Docker Build)') {
            steps {
                sh "docker build -t ${IMAGE_NAME}:latest ."
            }
        }

        stage('4. Despliegue (Deploy)') {
            steps {
                sh """
                    docker rm -f ${CONTAINER_NAME} || true
                    docker run -d --name ${CONTAINER_NAME} -p 5000:5000 ${IMAGE_NAME}:latest
                """
            }
        }

        stage('5. Pruebas Automatizadas (OWASP ZAP)') {
            steps {
                catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
                    sh '''
                        sleep 10
                        mkdir -p zap-reports && chmod 777 zap-reports
                        docker run --rm -u root \
                          --network container:${CONTAINER_NAME} \
                          -v "$PWD/zap-reports:/zap/wrk:rw" \
                          ghcr.io/zaproxy/zaproxy:stable \
                          zap-full-scan.py -t http://localhost:5000 \
                          -r zap-report.html -J zap-report.json \
                          -m 2 -T 10
                    '''
                }
            }
            post {
                always {
                    archiveArtifacts artifacts: 'zap-reports/*', allowEmptyArchive: true
                }
            }
        }
    }
}