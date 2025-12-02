import os
import requests

from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view

from django.shortcuts import get_object_or_404

from .models import News
from .serializers import NewsSerializer



NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")


# F01: 데이터 수집 - NAVER 뉴스 API 연동
@api_view(["POST"])
def search_news(request):
    # client에서 title을 data에 담아서 전송
    query = request.data.get('title')
    
    # TODO: 검색어를 입력하지 않았을 경우 '검색어를 입력해주세요' 메시지 전송
    if not query:
        return Response(status=status.HTTP_400_BAD_REQUEST)
    
    url = 'https://openapi.naver.com/v1/search/news.json'
    headers = {
        'X-Naver-Client-Id': NAVER_CLIENT_ID,
        'X-Naver-Client-Secret': NAVER_CLIENT_SECRET
    }
    params = {
        "query": query
    }
    
    res = requests.get(url, headers=headers, params=params)
    # 오류 발생시 예외를 발생시킴
    res.raise_for_status()
    # json 문자열을 파이썬 dict로 변환
    data = res.json()
    
    # NAVER API Docs
    # "JSON 형식의 결괏값에서는 items 속성의 JSON 배열로 개별 검색 결과를 반환합니다."
    # 딕셔너리 형태의 데이터라서 get으로 찾는다.
    
    for item in data.get('items', []):
        title = item.get('title', '')
        link = item.get('link', '')
        description = item.get('description', '')
        pub_date = item.get('pubDate', '')
        
        News.objects.get_or_create(
            title=title,
            # title unique로 중복을 막음
            # defaults: get의 경우에는 무시하고, create의 경우에만 쓰이는 필드들
            # 우리의 경우 조회할 때는 title로만 검색하고, 생성할 때는 모두 필요하기 때문
            # if 제목이 이미 DB에 존재할 경우 -> get, else create
            defaults={
                'description': description,
                'link': link,
                'pub_date': pub_date,
            },
        )
        
    return Response(status=status.HTTP_201_CREATED)


# F02: 데이터 조회 - 전체 뉴스 목록 출력
@api_view(["GET", "POST"])
def get_news_list(request):
    
    qs = News.objects.all().order_by("-pub_date")
    serializer = NewsSerializer(qs, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


# F03: 상세 보기 - 뉴스 상세 내용 표시
def get_news_detail(request):
    return


# F04: 인터렉션 - 북마크 기능 구현
def toggle_bookbark(request):
    return


# F05: 필터링 - 전체 / 북마크 보기 전환
def filter_news(request):
    return