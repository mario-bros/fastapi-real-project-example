# edit the service as in your ecosystem.config.js
pm2 stop bgm-revamp-service
pm2 delete bgm-revamp-service
pm2 start /home/ubuntu/insights/ecosystem.config.js --only bgm-revamp-service