#!/bin/bash
# uso: gravar.sh <pasta>  — grava cada frase de frases.txt no app (persona padrão)
cd /home/claude/scripts; i=0
while IFS= read -r f; do i=$((i+1)); TEXTO="$f" SAIDA="/home/claude/fixar/$1/f$i.wav" timeout 300 node app-local.cjs >/dev/null 2>&1 || echo "falhou $i"; done < /home/claude/fixar/frases.txt
ls /home/claude/fixar/$1
