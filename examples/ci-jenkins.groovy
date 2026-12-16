pipeline {
  agent any
  stages {
    stage('EnvDoctor') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
