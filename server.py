from flask import Flask, Response, jsonify, request
from flask.views import MethodView
from sqlalchemy.exc import IntegrityError

from db import Session, Advertisement
from errors import HttpError
from schema import CreateAdvertisement, UpdateAdvertisement, validate


app = Flask('app')

@app.before_request
def before_request():
    session = Session()
    request.session = session

@app.after_request
def after_request(response: Response):
    request.session.close()

    return response

@app.errorhandler(HttpError)
def error_handler(err: HttpError):
    response = jsonify({"error": err.message})
    response.status_code = err.status_code

    return response


def get_advertisement(advertisement_id: int) -> Advertisement:
    advertisement = request.session.get(Advertisement, advertisement_id)

    if advertisement is None:
        raise HttpError(404, 'Advertisement not found')

    return advertisement


def add_advertisement(advertisement: Advertisement):
    request.session.add(advertisement)

    try:
        request.session.commit()
    except IntegrityError:
        raise HttpError(400, 'Advertisement already exists')


class AdvertisementView(MethodView):
    def get(self, advertisement_id=None) -> dict:
        if advertisement_id is not None:
            advertisement = get_advertisement(advertisement_id)

            return jsonify(advertisement.dict)

        advertisements = request.session.query(Advertisement).all()

        return jsonify([advertisement.dict for advertisement in advertisements])


    def post(self) -> dict:
        json_data = validate(request.json, CreateAdvertisement)
        advertisement = Advertisement(
            title=json_data['title'],
            description=json_data['description'],
            owner=json_data['owner']
        )
        add_advertisement(advertisement)

        return jsonify(advertisement.id_dict)


    def patch(self, advertisement_id: int) -> dict:
        json_data = validate(request.json, UpdateAdvertisement)
        advertisement = get_advertisement(advertisement_id)

        if 'title' in json_data:
            advertisement.title = json_data['title']
        if 'description' in json_data:
            advertisement.description = json_data['description']

        try:
            request.session.commit()
        except IntegrityError:
            raise HttpError(400, 'Advertisement already exists')

        return jsonify(advertisement.dict)


    def delete(self, advertisement_id: int) -> tuple:
        advertisement = get_advertisement(advertisement_id)
        request.session.delete(advertisement)
        request.session.commit()

        return '', 204


advertisement_view = AdvertisementView.as_view('advertisement')

app.add_url_rule('/api/v1/advertisements', view_func=advertisement_view, methods=['GET', 'POST'])
app.add_url_rule('/api/v1/advertisements/<int:advertisement_id>', view_func=advertisement_view, methods=['GET', 'PATCH', 'DELETE'])

app.run()
