// Le même pipeline que .github/workflows/ci.yml, exécuté par Jenkins
pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        timeout(time: 20, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    stages {
        stage('Installer') {
            steps {
                sh '''
                    python3 -m venv --clear venv
                    . venv/bin/activate
                    pip install --quiet -r requirements.txt -r requirements-dev.txt
                '''
            }
        }
        stage('Entraîner') {
            steps {
                sh '. venv/bin/activate && python ci/entrainer_ci.py'
            }
        }
        stage('Tester') {
            steps {
                sh '. venv/bin/activate && pytest tests -v'
            }
        }
        // Les étapes suivantes ne s'exécutent que si tout est vert
        stage('Image') {
            steps {
                sh 'docker build -f docker/Dockerfile -t tetouan-api:jenkins .'
            }
        }
        stage('Vérifier') {
            steps {
                sh 'sh ci/verifier_image.sh tetouan-api:jenkins'
            }
        }
    }
}
