# Docker

Ci contre voici un workflow classique quand vous écrirez un code : 

![image](https://user-images.githubusercontent.com/62567511/208718154-88952bcd-ffb4-430e-93ca-e403b059ef4e.png)

Imaginons que nous travaillons en équipe sur un repository et que nous sommes plusieurs à pousser vers ce dernier.
Après avoir écris le code et avoir fait quelques tests sur l'ordinateur, nous sommes prêt à apporter la nouvelle feature ou le fix au repository.

Si nous avons créer une chaine d'intégration continu avec par exemple GitHub Action cela nous permet de savoir si tout est toujours fonctionnel.
Pour cela nous pouvons utiliser : 

- Des tests basiques de notre solution
- Des tests unitaires
- Des tests d'intégration

Si tout les tests passent on peux aussi imaginer passer quelques outils afin de vérifier la qualité de notre code (QA).
Avant de déployer le code en production.

Cela permet aux équipes d'améliorer le code pour faciliter l'intégration et permet d'accélérer le développement car cela permet de détecter les bugs plus facilement.

## Pourquoi utiliser docker ?

Docker est une plateforme qui permet de faire tourner les tests dans un environnement virtuel appelé "container".

Ce dernier se différencie d'une machine virtuelle car une machine virtuelle va faire tourner un OS supplémentaire et différentes couches qui utilise beaucoup de mémoire sur l'ordinateur hôte.
Docker lui ne fait pas tourner en entier un nouveau OS.

![image](https://user-images.githubusercontent.com/62567511/208720165-ccc34d11-c6dd-40c1-b2cc-4f61720fc108.png)

## Commencer avec docker

Sous Windows on peux commencer par télécharger [Docker Desktop](https://www.docker.com/).
Sous Linux `sudo apt-get install docker.io`

- Premièrement il faudra créer un dossier pour votre projet docker sur votre ordinateur.

Nous allons ensuite pour notre exemple créer un dossier "Hello-Docker" puis utiliser une image officielle que propose docker sur [hub.docker.com](hub.docker.com)

Pour cela toujours dans notre dossier il faudra créer un fichier appelé `Dockerfile` (Le nom de fichier est important)

Je vous propose ensuite le contenu suivant pour votre fichier : 

```
# Fetch ubuntu image
FROM ubuntu:22.04

# Install Python on image
RUN \
    apt-get update && \
    apt-get install -y python3 && \
    apt-get install -y build-essential
    
# Create a directory for our tests
RUN mkdir /tests

# Copy in our Python script
COPY test.py /tests/test.py

# Copy in our program under test
COPY main.c /tests/main.c

# Command that will be invoked when container starts
ENTRYPOINT ["python3", "tests/test.py"]
```

(Cf tutoriel Digitick)

















# Continuous_Integration

Installation de docker 


Faire un build de l'image docker
`docker build -t monimage .`

![Pipeline](https://i.stack.imgur.com/04Ffl.png)