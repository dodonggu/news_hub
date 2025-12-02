from django.db import models


class News(models.Model):
    # F01: 뉴스 제목을 기준으로 중복 저장을 방지
    title = models.CharField(max_length=250, unique=True)
    description = models.TextField()
    link = models.URLField()
    pub_date = models.CharField(max_length=250)
    is_bookmarked = models.BooleanField(default=False)
    
    def __str__(self):
        return self.title