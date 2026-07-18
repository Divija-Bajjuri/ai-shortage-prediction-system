package com.divija.ai_shortage_prediction_system.repository;

import com.divija.ai_shortage_prediction_system.entity.NewsArticle;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface NewsArticleRepository extends JpaRepository<NewsArticle, Long> {

    List<NewsArticle> findByAffectedState(String affectedState);

    List<NewsArticle> findByAffectedDistrict(String affectedDistrict);

    List<NewsArticle> findByCategory(String category);

}