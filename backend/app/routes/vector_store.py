# app/routes/vector_store.py
from flask import Blueprint, jsonify, request
from app.models.followers import UserVectorStore
from app.services.vector_store import VectorStoreService
from app.extensions import db
from flask_cors import cross_origin
import os
import uuid
from flask_login import login_required, current_user

vector_store_bp = Blueprint('vector_store', __name__)
vector_store_service = VectorStoreService()

@vector_store_bp.route('/generate-embeddings/<username>', methods=['POST'])
@cross_origin()
@login_required
def generate_embeddings(username):
    try:
        # Get the text content from request
        data = request.get_json()
        if not data or 'text_content' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing text content in request'
            }), 400

        text_content = data['text_content']
        
        # Check if user already has a vector store
        existing_vector_store = UserVectorStore.query.filter_by(username=username, user_id=current_user.id).first()
        
        if existing_vector_store:
            # Use existing store name to overwrite previous embeddings
            store_name = existing_vector_store.vector_store_name
            # Update the vector store
            vector_store_service.generate_embeddings(text_content, store_name)
            # No need to create a new database record
        else:
            # Generate a unique name for the vector store
            store_name = f"{username}_{str(uuid.uuid4())}"
            # Generate embeddings and save to vector store
            vector_store_service.generate_embeddings(text_content, store_name)
            # Create new vector store record
            vector_store = UserVectorStore(
                user_id=current_user.id,
                username=username,
                vector_store_name=store_name
            )
            db.session.add(vector_store)
            db.session.commit()
        
        # If we're updating an existing record, commit the transaction
        if existing_vector_store:
            db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Embeddings generated successfully',
            'vector_store_name': store_name
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@vector_store_bp.route('/search/<username>', methods=['POST'])
@cross_origin()
@login_required
def search_vector_store(username):
    try:
        # Get the query from request
        data = request.get_json()
        if not data or 'query' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing query in request'
            }), 400

        query = data['query']
        
        # Get the user's vector store
        vector_store = UserVectorStore.query.filter_by(username=username, user_id=current_user.id).first()
        if not vector_store:
            return jsonify({
                'success': False,
                'error': f'No vector store found for username: {username}'
            }), 404
        
        # Perform similarity search
        results = vector_store_service.similarity_search(
            vector_store.vector_store_name,
            query
        )
        
        # Format results
        formatted_results = [
            {'content': doc.page_content, 'metadata': doc.metadata}
            for doc in results
        ]
        
        return jsonify({
            'success': True,
            'results': formatted_results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500