FROM python:3.10.7

ENV LANG C.UTF-8
ENV TZ=etc/UTC
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

COPY . .

RUN python3.9 -m pip install -r requirements.txt

CMD ["python3.9", "launcher.py"]