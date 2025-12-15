# base image
FROM node:20

# set working directory
WORKDIR /app

# copy dependencies
COPY package*.json ./

# install dependencies
RUN npm install

# copy source code
COPY . .

# build code
RUN npm run build

# expose port
EXPOSE 5000

# start the app
CMD ["node", "dist/index.js"]

