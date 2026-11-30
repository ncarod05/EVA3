pipeline {
    agent any

    environment {
        IMAGE_NAME = "securedev-app"
        CONTAINER_NAME = "securedev-app"
    }

    stages {
        stage('1. Auditoría de Dependencias (pip-audit)') {
            steps {
<<<<<<< HEAD
                sh '''
                    docker run --rm -v "$PWD:/app" -w /app python:3.11-slim \
                    sh -c "pip install -q pip-audit && pip-audit -r requirements.txt"
                '''
=======
                catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
                    sh '''
                        docker run --rm --volumes-from $(hostname) -w "$PWD" python:3.11-slim \
                        sh -c "pip install -q pip-audit && pip-audit -r requirements.txt"
                    '''
                }
>>>>>>> feat/owasp-zap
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
                        mkdir -p zap-reports
                        docker rm -f zap-scan || true
                        docker volume rm -f zap-wrk || true
                        set +e
                        docker run --name zap-scan -u root \
                          --network container:${CONTAINER_NAME} \
                          -v zap-wrk:/zap/wrk \
                          ghcr.io/zaproxy/zaproxy:stable \
                          zap-full-scan.py -t http://localhost:5000 \
                          -r zap-report.html -J zap-report.json -m 2 -T 10
                        ZAP_EXIT=$?
                        set -e
                        docker cp zap-scan:/zap/wrk/zap-report.html zap-reports/
                        docker cp zap-scan:/zap/wrk/zap-report.json zap-reports/
                        docker rm zap-scan
                        docker volume rm zap-wrk
                        exit $ZAP_EXIT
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