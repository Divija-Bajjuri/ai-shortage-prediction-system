package com.divija.ai_shortage_prediction_system.repository;

import com.divija.ai_shortage_prediction_system.entity.State;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface StateRepository extends JpaRepository<State, Long> {
}
