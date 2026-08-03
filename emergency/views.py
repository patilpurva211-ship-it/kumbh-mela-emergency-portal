from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.conf import settings

import json
import requests

from .models import (
    EmergencyRequest,
    LostFound,
    MedicalCamp,
    Ambulance
)


# =========================================================
# AI EMERGENCY PRIORITY DETECTION
# =========================================================

def detect_emergency_priority(description):

    description = (description or '').lower().strip()

    critical_keywords = [

        # Heart / Chest
        'chest pain',
        'chest pressure',
        'chest tightness',
        'heart attack',
        'cardiac arrest',
        'heart problem',
        'heart pain',

        # Breathing
        'breathing problem',
        'difficulty breathing',
        'cannot breathe',
        'can not breathe',
        'not breathing',
        'shortness of breath',
        'breathlessness',
        'suffocation',
        'choking',

        # Consciousness
        'unconscious',
        'not conscious',
        'lost consciousness',
        'unresponsive',
        'coma',

        # Severe bleeding
        'heavy bleeding',
        'severe bleeding',
        'uncontrolled bleeding',
        'blood loss',
        '大量 bleeding',

        # Major accidents
        'major accident',
        'serious accident',
        'road accident',
        'car accident',
        'bus accident',
        'train accident',

        # Severe injuries
        'severe injury',
        'critical condition',
        'life threatening',
        'life threatening condition',
        'major injury',

        # Stroke
        'stroke',
        'face drooping',
        'speech problem',
        'paralysis',

        # Marathi
        'छातीत दुखत',
        'छातीत वेदना',
        'हृदयविकाराचा झटका',
        'श्वास घेता येत नाही',
        'श्वास घेण्यास त्रास',
        'दम लागतोय',
        'श्वास कोंडला',
        'बेशुद्ध',
        'शुद्ध हरपली',
        'खूप रक्तस्त्राव',
        'जास्त रक्तस्त्राव',
        'रक्त थांबत नाही',
        'गंभीर अपघात',
        'मोठा अपघात',
        'गंभीर दुखापत',
        'पक्षाघात'
    ]

    serious_keywords = [

        # Injuries
        'fracture',
        'broken bone',
        'broken arm',
        'broken leg',
        'serious injury',
        'severe pain',
        'deep wound',
        'open wound',
        'head injury',
        'spinal injury',

        # Burns
        'burn',
        'severe burn',
        'chemical burn',
        'electrical burn',

        # Fever / Infection
        'high fever',
        'very high fever',
        'infection',

        # Vomiting
        'vomiting blood',
        'blood in vomit',
        'continuous vomiting',

        # Neurological
        'dizzy',
        'dizziness',
        'fainting',
        'fainted',
        'seizure',
        'fits',

        # Allergic reaction
        'allergic reaction',
        'severe allergy',
        'swelling face',
        'swelling throat',

        # Poison
        'poisoning',
        'poison',
        'toxic',

        # Animal bites
        'snake bite',
        'snakebite',
        'dog bite',
        'animal bite',

        # Marathi
        'हाड मोडले',
        'फ्रॅक्चर',
        'गंभीर दुखापत',
        'जास्त वेदना',
        'खोल जखम',
        'डोक्याला दुखापत',
        'पाठीला दुखापत',
        'भाजले',
        'भाजले आहे',
        'जास्त ताप',
        'रक्ताची उलटी',
        'चक्कर',
        'चक्कर येत',
        'बेशुद्ध पड',
        'फिट आली',
        'झटका आला',
        'साप चावला',
        'कुत्रा चावला',
        'विषबाधा'
    ]

    # Check Critical
    for keyword in critical_keywords:
        if keyword in description:
            return 'Critical'

    # Check Serious
    for keyword in serious_keywords:
        if keyword in description:
            return 'Serious'

    # Default
    return 'Normal'


# =========================================================
# FIRST AID EMERGENCY DATABASE
# =========================================================

FIRST_AID_DATABASE = {

    'bleeding': {
        'keywords': [
            'bleeding',
            'blood coming',
            'blood loss',
            'bleed',
            'रक्तस्त्राव',
            'रक्त येत',
            'रक्त वाहत',
            'रक्त थांबत नाही'
        ],
        'title': 'Bleeding',
        'guidance': [
            'Keep the injured person calm.',
            'Apply firm direct pressure using a clean cloth or sterile dressing.',
            'Keep pressure continuously until bleeding slows or medical help arrives.',
            'If the cloth becomes soaked, place another cloth over it instead of removing the first one.',
            'Seek emergency medical help for heavy or uncontrolled bleeding.'
        ]
    },

    'headache': {
        'keywords': [
            'headache',
            'head ache',
            'head pain',
            'pain in head',
            'severe headache',
            'bad headache',
            'mild headache',
            'sudden headache',
            'throbbing headache',
            'migraine',
            'head is hurting',
            'my head hurts',
            'डोके दुखत',
            'डोकेदुखी',
            'डोकं दुखत',
            'डोकं दुखतं',
            'डोक्याला दुखत',
            'डोक्यात दुखत',
            'डोके खूप दुखत',
            'डोकं खूप दुखत',
            'डोक्यात वेदना',
            'डोक्याला वेदना'
        ],
        'title': 'Headache',
        'guidance': [
            'Move to a quiet and comfortable place and allow the person to rest.',
            'Encourage the person to drink water if they are fully conscious and able to drink.',
            'Avoid bright lights, loud noise, and strenuous physical activity.',
            'Do not take or give medicines unless they are normally prescribed or recommended by a healthcare professional.',
            'Seek urgent medical help if the headache is sudden and extremely severe, follows a head injury, or occurs with confusion, weakness, difficulty speaking, seizures, or loss of consciousness.'
        ]
    },

    'body_pain': {
        'keywords': [
            'body pain',
            'body ache',
            'pain all over body',
            'whole body pain',
            'muscle pain',
            'अंग दुखत',
            'अंगदुखी',
            'संपूर्ण शरीर दुखत',
            'शरीर दुखत'
        ],
        'title': 'Body Pain',
        'guidance': [
            'Rest in a comfortable place.',
            'Drink enough fluids if you are able to drink safely.',
            'Avoid strenuous physical activity.',
            'Monitor for fever or other symptoms.',
            'Seek medical attention if the pain is severe, persistent, or associated with serious symptoms.'
        ]
    },

    'weakness': {
        'keywords': [
            'weakness',
            'feeling weak',
            'very weak',
            'body weakness',
            'weak body',
            'कमजोरी',
            'अशक्तपणा',
            'अशक्त वाटत',
            'खूप अशक्त'
        ],
        'title': 'Weakness',
        'guidance': [
            'Sit or lie down safely and rest.',
            'Drink water if you are fully conscious and able to drink.',
            'Avoid standing suddenly.',
            'If weakness is sudden or affects one side of the body, seek emergency medical help immediately.',
            'Seek medical attention if weakness is severe, persistent, or associated with chest pain, breathing difficulty, confusion, or fainting.'
        ]
    },

    'cold_cough': {
        'keywords': [
            'cold',
            'common cold',
            'cough',
            'dry cough',
            'running nose',
            'sneezing',
            'सर्दी',
            'खोकला',
            'कोरडा खोकला',
            'नाक वाहत',
            'शिंका'
        ],
        'title': 'Cold / Cough',
        'guidance': [
            'Rest and drink enough fluids.',
            'Keep warm and avoid exposure to smoke or other irritants.',
            'Maintain good hand hygiene.',
            'Use only medicines that are appropriate for you and follow professional advice.',
            'Seek medical help if there is difficulty breathing, chest pain, persistent high fever, or worsening symptoms.'
        ]
    },

    'dehydration': {
        'keywords': [
            'dehydration',
            'dehydrated',
            'very thirsty',
            'dry mouth',
            'not enough water',
            'पाणी कमी',
            'शरीरात पाणी कमी',
            'डिहायड्रेशन',
            'खूप तहान'
        ],
        'title': 'Dehydration',
        'guidance': [
            'Move to a cool and comfortable place.',
            'Drink small frequent amounts of safe water or oral rehydration solution if fully conscious.',
            'Avoid excessive physical activity.',
            'Monitor for dizziness, weakness, or reduced urination.',
            'Seek medical help for severe dehydration, confusion, fainting, or inability to drink.'
        ]
    },

    'foot_injury': {
        'keywords': [
            'foot injury',
            'foot pain',
            'injured foot',
            'hurt my foot',
            'पायाला दुखापत',
            'पाय दुखतो',
            'पायाला लागले'
        ],
        'title': 'Foot Injury',
        'guidance': [
            'Rest the injured foot.',
            'Avoid putting unnecessary weight on it.',
            'Apply a cold pack wrapped in cloth to reduce swelling.',
            'Elevate the foot if comfortable.',
            'Seek medical attention if there is severe pain, deformity, or inability to walk.'
        ]
    },

    'hand_injury': {
        'keywords': [
            'hand injury',
            'hand pain',
            'injured hand',
            'hurt my hand',
            'हाताला दुखापत',
            'हात दुखतो',
            'हाताला लागले'
        ],
        'title': 'Hand Injury',
        'guidance': [
            'Rest the injured hand.',
            'Apply a cold pack wrapped in cloth for swelling.',
            'Keep the hand elevated if comfortable.',
            'Avoid unnecessary movement if a fracture is suspected.',
            'Seek medical attention for severe pain, deformity, numbness, or inability to move the hand.'
        ]
    },

    'leg_injury': {
        'keywords': [
            'leg injury',
            'leg pain',
            'injured leg',
            'hurt my leg',
            'पायाला दुखापत',
            'पाय दुखतो',
            'पायाला लागले',
            'पायात दुखत'
        ],
        'title': 'Leg Injury',
        'guidance': [
            'Rest the injured leg.',
            'Avoid unnecessary walking or putting weight on the injured area.',
            'Apply a cold pack wrapped in cloth to reduce swelling.',
            'Elevate the leg if comfortable.',
            'Seek medical attention for severe pain, deformity, or inability to walk.'
        ]
    },

    'chest_pain': {
        'keywords': [
            'chest pain',
            'chest pressure',
            'chest tightness',
            'heart pain',
            'छातीत दुखत',
            'छातीत वेदना',
            'छाती दुखते'
        ],
        'title': 'Chest Pain',
        'guidance': [
            'Stop physical activity and sit or rest in a comfortable position.',
            'Keep the person calm and avoid unnecessary movement.',
            'Loosen tight clothing.',
            'Do not give food or drink if the person is having severe difficulty breathing or is unconscious.',
            'Seek emergency medical assistance immediately if the pain is severe, sudden, or associated with breathing difficulty.'
        ]
    },

    'breathing': {
        'keywords': [
            'breathing problem',
            'difficulty breathing',
            'cannot breathe',
            'shortness of breath',
            'breathlessness',
            'दम लागतो',
            'श्वास घेता येत नाही',
            'श्वास घेण्यास त्रास'
        ],
        'title': 'Breathing Difficulty',
        'guidance': [
            'Help the person sit upright in a comfortable position.',
            'Keep the area well ventilated.',
            'Loosen tight clothing around the neck and chest.',
            'Stay with the person and keep them calm.',
            'Call emergency medical services immediately if breathing is severe or worsening.'
        ]
    },

    'burn': {
        'keywords': [
            'burn',
            'burned',
            'burnt',
            'scald',
            'fire burn',
            'hot water burn',
            'chemical burn',
            'भाजले',
            'भाजले आहे',
            'चटका'
        ],
        'title': 'Burn',
        'guidance': [
            'Move away from the source of heat if it is safe to do so.',
            'Cool the burn under cool running water for about 20 minutes.',
            'Remove jewelry or tight items near the injured area if they are not stuck to the skin.',
            'Do not apply ice, butter, toothpaste, or oil to the burn.',
            'Cover the burn loosely with a clean non-stick dressing and seek medical help for serious burns.'
        ]
    },

    'fracture': {
        'keywords': [
            'fracture',
            'broken bone',
            'broken arm',
            'broken leg',
            'bone broken',
            'हाड मोडले',
            'फ्रॅक्चर',
            'हाड तुटले'
        ],
        'title': 'Fracture / Broken Bone',
        'guidance': [
            'Keep the injured area as still as possible.',
            'Do not try to straighten or push the bone back into position.',
            'Support the injured limb with a splint or padding if trained to do so.',
            'Apply a cold pack wrapped in cloth to reduce swelling.',
            'Seek medical attention as soon as possible.'
        ]
    },

    'dizziness': {
        'keywords': [
            'dizziness',
            'dizzy',
            'feeling dizzy',
            'chakkar',
            'चक्कर',
            'चक्कर येत',
            'गरगर'
        ],
        'title': 'Dizziness',
        'guidance': [
            'Help the person sit or lie down safely to prevent falling.',
            'Keep the person in a cool and comfortable place.',
            'Allow them to rest and avoid sudden standing.',
            'If they are fully conscious, small amounts of water may be given.',
            'Seek medical help if dizziness is severe, repeated, or associated with chest pain, weakness, or loss of consciousness.'
        ]
    },

    'fainting': {
        'keywords': [
            'fainting',
            'fainted',
            'passed out',
            'lost consciousness',
            'बेशुद्ध पड',
            'शुद्ध हरपली'
        ],
        'title': 'Fainting',
        'guidance': [
            'Lay the person flat on their back.',
            'If there is no suspected injury, raise their legs slightly.',
            'Loosen tight clothing and allow fresh air.',
            'Check that they are breathing normally.',
            'If they do not regain consciousness quickly or are not breathing normally, seek emergency medical help immediately.'
        ]
    },

    'nose_bleeding': {
        'keywords': [
            'nose bleeding',
            'nose bleed',
            'blood from nose',
            'nose blood',
            'नाकातून रक्त',
            'नाकातून रक्त येत'
        ],
        'title': 'Nose Bleeding',
        'guidance': [
            'Sit upright and lean slightly forward.',
            'Pinch the soft part of the nose continuously for about 10 to 15 minutes.',
            'Breathe through the mouth.',
            'Do not tilt the head backward.',
            'Seek medical help if bleeding is heavy or does not stop.'
        ]
    },

    'head_injury': {
        'keywords': [
            'head injury',
            'head चोट',
            'hit on head',
            'head bleeding',
            'डोक्याला दुखापत',
            'डोक्याला मार'
        ],
        'title': 'Head Injury',
        'guidance': [
            'Keep the person still and calm.',
            'Do not move the neck unnecessarily.',
            'Apply gentle pressure around a minor bleeding wound using clean cloth unless a skull injury is suspected.',
            'Monitor the person for vomiting, confusion, worsening headache, or loss of consciousness.',
            'Seek urgent medical attention for significant head injuries.'
        ]
    },

    'dog_bite': {
        'keywords': [
            'dog bite',
            'dog bite me',
            'dog attacked',
            'कुत्रा चावला',
            'कुत्र्याने चावले'
        ],
        'title': 'Dog Bite',
        'guidance': [
            'Wash the wound thoroughly with soap and running water.',
            'Do not tightly close or seal the wound yourself.',
            'Apply gentle pressure with clean cloth if there is bleeding.',
            'Seek medical care promptly for wound assessment and possible rabies prevention.',
            'If possible, note information about the dog without putting yourself at risk.'
        ]
    },

    'snake_bite': {
        'keywords': [
            'snake bite',
            'snakebite',
            'snake bit me',
            'साप चावला',
            'सापाने चावले'
        ],
        'title': 'Snake Bite',
        'guidance': [
            'Keep the person calm and as still as possible.',
            'Keep the bitten limb still and avoid unnecessary movement.',
            'Remove rings, watches, or tight items from the affected limb.',
            'Do not cut the wound, suck out venom, or apply a tourniquet.',
            'Seek emergency medical treatment immediately.'
        ]
    },

    'cut_wound': {
        'keywords': [
            'cut',
            'deep cut',
            'wound',
            'open wound',
            'जखम',
            'कापले',
            'कापले आहे'
        ],
        'title': 'Cut / Wound',
        'guidance': [
            'Wash your hands before helping if possible.',
            'Apply gentle direct pressure to control bleeding.',
            'Clean a minor wound with clean running water.',
            'Cover the wound with a clean dressing.',
            'Seek medical attention for deep wounds, heavy bleeding, or wounds requiring stitches.'
        ]
    },

    'fever': {
        'keywords': [
            'fever',
            'high fever',
            'temperature',
            'ताप',
            'जास्त ताप'
        ],
        'title': 'Fever',
        'guidance': [
            'Allow the person to rest in a comfortable place.',
            'Encourage fluids if the person is awake and able to drink.',
            'Keep clothing comfortable and avoid excessive covering.',
            'Monitor the temperature if a thermometer is available.',
            'Seek medical help for very high fever, severe symptoms, or fever in a vulnerable person.'
        ]
    },

    'vomiting': {
        'keywords': [
            'vomiting',
            'vomit',
            'throwing up',
            'उलटी',
            'उलटी होत'
        ],
        'title': 'Vomiting',
        'guidance': [
            'Keep the person resting in a comfortable position.',
            'Give small sips of clean water or oral rehydration solution if they are fully conscious.',
            'Avoid giving large amounts of fluid at once.',
            'Watch for signs of dehydration.',
            'Seek medical help if vomiting is persistent, severe, or contains blood.'
        ]
    },

    'diarrhea': {
        'keywords': [
            'diarrhea',
            'diarrhoea',
            'loose motion',
            'loose motions',
            'जुलाब',
            'संडास'
        ],
        'title': 'Diarrhea',
        'guidance': [
            'Give oral rehydration solution to prevent dehydration.',
            'Encourage small frequent sips of safe fluids.',
            'Maintain hand hygiene.',
            'Avoid unsafe food and water.',
            'Seek medical attention for severe dehydration, blood in stool, or persistent symptoms.'
        ]
    },

    'choking': {
        'keywords': [
            'choking',
            'choke',
            'food stuck',
            'something stuck in throat',
            'गळ्यात अडकले',
            'घशात अडकले',
            'गुदमरतोय'
        ],
        'title': 'Choking',
        'guidance': [
            'If the person can cough or speak, encourage them to cough.',
            'If they cannot breathe, speak, or cough effectively, immediate emergency assistance is required.',
            'Use appropriate choking first-aid techniques only if you are trained.',
            'Call emergency medical services immediately for severe choking.',
            'If the person becomes unconscious, begin emergency response according to your training.'
        ]
    },

    'allergy': {
        'keywords': [
            'allergy',
            'allergic reaction',
            'allergic',
            'face swelling',
            'throat swelling',
            'अॅलर्जी',
            'अॅलर्जिक',
            'चेहरा सुजला'
        ],
        'title': 'Allergic Reaction',
        'guidance': [
            'Move away from the suspected allergen if possible.',
            'Keep the person calm and monitor their breathing.',
            'If the person has a prescribed emergency allergy medication, help them use it according to their medical plan.',
            'Seek emergency medical help immediately if there is difficulty breathing or swelling of the throat or tongue.',
            'Do not leave the person alone during a severe reaction.'
        ]
    },

    'electric_shock': {
        'keywords': [
            'electric shock',
            'electrical shock',
            'electricity shock',
            'करंट लागला',
            'वीज लागली',
            'इलेक्ट्रिक शॉक'
        ],
        'title': 'Electric Shock',
        'guidance': [
            'Do not touch the person while they are still in contact with the electrical source.',
            'Switch off the electricity source if it is safe to do so.',
            'Call emergency medical assistance.',
            'Check breathing and responsiveness once the person is safe.',
            'Seek medical evaluation even if the person initially appears well.'
        ]
    },

    'heat_exhaustion': {
        'keywords': [
            'heat exhaustion',
            'heat illness',
            'overheated',
            'too much heat',
            'उष्माघात',
            'उन्हामुळे त्रास',
            'गरमीमुळे त्रास'
        ],
        'title': 'Heat Exhaustion',
        'guidance': [
            'Move the person to a cool and shaded place.',
            'Loosen unnecessary clothing.',
            'Cool the person using cool wet cloths or fans.',
            'If fully conscious, give small sips of cool water.',
            'Seek emergency medical help if the person becomes confused, unconscious, or severely unwell.'
        ]
    },

    'eye_injury': {
        'keywords': [
            'eye injury',
            'eye pain',
            'something in eye',
            'dust in eye',
            'chemical in eye',
            'डोळ्याला दुखापत',
            'डोळ्यात काही गेले',
            'डोळ्यात धूळ'
        ],
        'title': 'Eye Injury',
        'guidance': [
            'Do not rub the eye.',
            'If a small particle is present, rinse the eye gently with clean water.',
            'Do not attempt to remove an object embedded in the eye.',
            'For chemical exposure, immediately rinse the eye with clean running water and seek urgent medical help.',
            'Seek medical attention for severe pain, vision changes, or significant injury.'
        ]
    },

    'ear_problem': {
        'keywords': [
            'ear pain',
            'ear bleeding',
            'something in ear',
            'कान दुखत',
            'कानातून रक्त'
        ],
        'title': 'Ear Problem',
        'guidance': [
            'Do not insert objects into the ear.',
            'Keep the person comfortable.',
            'Do not attempt to remove a deeply stuck object.',
            'Seek medical attention for bleeding, severe pain, or foreign objects.'
        ]
    },

    'stomach_pain': {
        'keywords': [
            'stomach pain',
            'abdominal pain',
            'belly pain',
            'पोट दुखत',
            'पोटात दुखत'
        ],
        'title': 'Stomach Pain',
        'guidance': [
            'Allow the person to rest comfortably.',
            'Avoid heavy food until the cause is clearer.',
            'Give small amounts of water if they can drink safely.',
            'Do not give medicines unless prescribed or advised by a healthcare professional.',
            'Seek urgent medical help for severe sudden pain, fainting, repeated vomiting, or blood in vomit or stool.'
        ]
    },

    'back_pain': {
        'keywords': [
            'back pain',
            'back injury',
            'पाठ दुखत',
            'पाठीला दुखापत'
        ],
        'title': 'Back Pain / Injury',
        'guidance': [
            'Help the person find a comfortable position.',
            'Avoid unnecessary lifting or twisting.',
            'If the injury followed a major accident, avoid moving the person unless necessary for immediate safety.',
            'Seek medical attention for severe pain, weakness, numbness, or loss of bladder or bowel control.'
        ]
    },

    'seizure': {
        'keywords': [
            'seizure',
            'seizures',
            'fits',
            'convulsion',
            'fit आली',
            'फिट',
            'झटका आला'
        ],
        'title': 'Seizure / Fits',
        'guidance': [
            'Protect the person from nearby dangerous objects.',
            'Do not restrain their movements.',
            'Do not put anything in their mouth.',
            'Once the seizure stops, place them on their side if they are breathing normally.',
            'Seek emergency medical help if the seizure lasts several minutes, repeats, or the person has difficulty breathing afterward.'
        ]
    },

    'poisoning': {
        'keywords': [
            'poisoning',
            'poison',
            'swallowed poison',
            'toxic substance',
            'विषबाधा',
            'विष घेतले',
            'विष प्यायले'
        ],
        'title': 'Poisoning',
        'guidance': [
            'Move away from the source of exposure if it is safe.',
            'Call emergency medical services or a poison control service immediately.',
            'Do not induce vomiting unless specifically instructed by a medical professional.',
            'Keep the container or information about the substance if available.',
            'Seek emergency medical assistance immediately.'
        ]
    },

    'sprain': {
        'keywords': [
            'sprain',
            'twisted ankle',
            'twisted leg',
            'ankle injury',
            'घोटा मुरगळला',
            'पाय मुरगळला'
        ],
        'title': 'Sprain',
        'guidance': [
            'Rest the injured area.',
            'Apply a cold pack wrapped in cloth to reduce swelling.',
            'Elevate the injured limb if comfortable.',
            'Avoid putting unnecessary weight on the injured area.',
            'Seek medical help if there is severe pain, deformity, or inability to use the limb.'
        ]
    },

    'diabetes': {
        'keywords': [
            'diabetes',
            'diabetic',
            'low sugar',
            'high sugar',
            'blood sugar',
            'मधुमेह',
            'शुगर कमी',
            'शुगर जास्त'
        ],
        'title': 'Diabetes-Related Emergency',
        'guidance': [
            'If the person is conscious and able to swallow, follow their prescribed diabetes emergency plan.',
            'If they appear confused, unconscious, or unable to swallow, do not give food or drink by mouth.',
            'Keep the person safe and monitor their condition.',
            'Seek urgent medical assistance for severe symptoms or loss of consciousness.'
        ]
    },

    'pregnancy': {
        'keywords': [
            'pregnant',
            'pregnancy',
            'pregnancy bleeding',
            'pregnancy pain',
            'गर्भवती',
            'गर्भधारणा',
            'गर्भावस्था'
        ],
        'title': 'Pregnancy Emergency',
        'guidance': [
            'Help the person rest in a comfortable position.',
            'Keep them calm and avoid unnecessary movement.',
            'Do not give medicines unless advised by a healthcare professional.',
            'Seek urgent medical care for heavy bleeding, severe abdominal pain, seizures, or loss of consciousness.',
            'Contact emergency medical services when symptoms are severe.'
        ]
    },

    'tooth_injury': {
        'keywords': [
            'tooth injury',
            'broken tooth',
            'tooth knocked out',
            'दात तुटला',
            'दात पडला',
            'दाताला दुखापत'
        ],
        'title': 'Tooth Injury',
        'guidance': [
            'Rinse the mouth gently with clean water.',
            'Apply clean gauze to control bleeding.',
            'For a knocked-out permanent tooth, handle it carefully by the crown and seek urgent dental care.',
            'Do not scrub the tooth root.',
            'Seek professional dental treatment as soon as possible.'
        ]
    },

    'minor_injury': {
        'keywords': [
            'minor injury',
            'small injury',
            'small wound',
            'हलकी दुखापत',
            'किरकोळ दुखापत'
        ],
        'title': 'Minor Injury',
        'guidance': [
            'Clean the injured area gently with clean water.',
            'Cover small wounds with a clean dressing.',
            'Apply a cold pack wrapped in cloth for minor swelling.',
            'Keep the injured area clean and dry.',
            'Seek medical help if symptoms worsen or the injury appears more serious than expected.'
        ]
    }
}


# =========================================================
# SAFE GENERIC EMERGENCY GUIDANCE
# =========================================================

SAFE_GENERIC_GUIDANCE = [

    'Stay calm and move to a safe place if possible.',

    'Do not attempt risky treatment or procedures.',

    'If the condition is severe or rapidly worsening, seek emergency medical assistance immediately.',

    'Describe the symptoms clearly to a healthcare professional.',

    'For serious emergencies, request an ambulance or visit the nearest medical facility.'

]


# =========================================================
# GEMINI AI FALLBACK
# =========================================================

def get_ai_emergency_response(emergency_description):

    api_key = getattr(
        settings,
        'GEMINI_API_KEY',
        ''
    )

    if not api_key:
        return None

    api_url = (
        'https://generativelanguage.googleapis.com/v1beta/models/'
        'gemini-2.0-flash:generateContent?key='
        + api_key
    )

    prompt = f"""
You are an emergency first-aid assistant for a public emergency assistance portal.

Analyze the following user's emergency description:

"{emergency_description}"

Return ONLY valid JSON.

The JSON must contain exactly these fields:

{{
    "category": "short emergency category name",
    "priority": "Critical, Serious, or Normal",
    "guidance": [
        "basic safe first-aid instruction 1",
        "basic safe first-aid instruction 2",
        "basic safe first-aid instruction 3",
        "basic safe first-aid instruction 4",
        "basic safe first-aid instruction 5"
    ]
}}

Rules:

1. Do not provide a medical diagnosis.
2. Provide only basic first-aid guidance.
3. Do not recommend risky procedures.
4. Do not prescribe medicines or give medication doses.
5. If the situation may be life-threatening, set priority to "Critical".
6. If urgent medical attention may be needed, set priority to "Serious".
7. Otherwise use "Normal".
8. Always advise emergency medical help when appropriate.
9. Keep guidance simple and practical.
10. Return JSON only. Do not use Markdown code fences.
"""

    payload = {
        'contents': [
            {
                'parts': [
                    {
                        'text': prompt
                    }
                ]
            }
        ]
    }

    try:

        response = requests.post(
            api_url,
            json=payload,
            timeout=15
        )

        response.raise_for_status()

        response_data = response.json()

        ai_text = (
            response_data
            .get('candidates', [{}])[0]
            .get('content', {})
            .get('parts', [{}])[0]
            .get('text', '')
        ).strip()

        if not ai_text:
            return None

        ai_text = ai_text.replace(
            '```json',
            ''
        ).replace(
            '```',
            ''
        ).strip()

        ai_result = json.loads(
            ai_text
        )

        category = ai_result.get(
            'category',
            'Emergency Information'
        )

        priority = ai_result.get(
            'priority',
            'Normal'
        )

        guidance = ai_result.get(
            'guidance',
            []
        )

        if priority not in [
            'Critical',
            'Serious',
            'Normal'
        ]:
            priority = detect_emergency_priority(
                emergency_description
            )

        if not isinstance(
            guidance,
            list
        ) or not guidance:
            return None

        guidance = [
            str(item).strip()
            for item in guidance
            if str(item).strip()
        ]

        if not guidance:
            return None

        return {
            'category': str(category).strip(),
            'priority': priority,
            'guidance': guidance
        }

    except Exception as e:

        print(
            'Gemini AI Error:',
            str(e)
        )

        return None


# =========================================================
# FIRST AID VIEW
# =========================================================

def first_aid(request):

    result = None
    emergency_input = ''

    if request.method == 'POST':

        emergency_input = request.POST.get(
            'emergency_type',
            ''
        ).strip()

        if not emergency_input:

            result = {
                'category': 'Emergency Information',
                'guidance': [
                    'Please describe your emergency or symptoms.',
                    'If you are experiencing a serious or life-threatening emergency, seek emergency medical assistance immediately.'
                ],
                'priority': 'Normal'
            }

        else:

            search_text = emergency_input.lower()

            for category, data in FIRST_AID_DATABASE.items():

                for keyword in data['keywords']:

                    if keyword.lower() in search_text:

                        result = {
                            'category': data['title'],
                            'guidance': data['guidance'],
                            'priority': detect_emergency_priority(
                                emergency_input
                            )
                        }

                        break

                if result:
                    break

            if not result:

                ai_result = get_ai_emergency_response(
                    emergency_input
                )

                if ai_result:

                    result = {
                        'category': ai_result['category'],
                        'guidance': ai_result['guidance'],
                        'priority': ai_result['priority'],
                        'ai_generated': True
                    }

                else:

                    result = {
                        'category': 'Emergency Information',
                        'guidance': SAFE_GENERIC_GUIDANCE,
                        'priority': detect_emergency_priority(
                            emergency_input
                        ),
                        'ai_generated': False
                    }

    return render(
        request,
        'first_aid.html',
        {
            'result': result,
            'emergency_input': emergency_input
        }
    )


# =========================================================
# HOME PAGE
# =========================================================

def home(request):

    return render(
        request,
        'index.html'
    )


# =========================================================
# AMBULANCE REQUEST + AI PRIORITY
# =========================================================

def ambulance(request):

    if request.method == 'POST':

        name = request.POST.get(
            'name'
        )

        phone = request.POST.get(
            'phone'
        )

        description = request.POST.get(
            'description',
            ''
        )

        latitude = request.POST.get(
            'latitude'
        )

        longitude = request.POST.get(
            'longitude'
        )

        priority = detect_emergency_priority(
            description
        )

        EmergencyRequest.objects.create(
            name=name,
            phone=phone,
            request_type='Ambulance',
            description=description,
            priority=priority,
            latitude=latitude,
            longitude=longitude
        )

        messages.success(
            request,
            f'🚑 Ambulance Request Sent Successfully! '
            f'Emergency Priority: {priority}. '
            f'Emergency assistance has been notified.'
        )

        return redirect(
            'home'
        )

    return render(
        request,
        'ambulance.html'
    )


# =========================================================
# LOST & FOUND
# =========================================================

def lost_found(request):

    if request.method == 'POST':

        person_name = request.POST.get(
            'person_name'
        )

        age = request.POST.get(
            'age'
        )

        description = request.POST.get(
            'description'
        )

        location = request.POST.get(
            'location'
        )

        report_type = request.POST.get(
            'report_type'
        )

        photo = request.FILES.get(
            'photo'
        )

        LostFound.objects.create(
            person_name=person_name,
            age=age,
            description=description,
            location=location,
            report_type=report_type,
            photo=photo
        )

        messages.success(
            request,
            '✅ Lost & Found Report Submitted Successfully! '
            'Admin has received your report.'
        )

        return redirect(
            'home'
        )

    return render(
        request,
        'lost_found.html'
    )


# =========================================================
# MEDICAL CAMP FINDER
# =========================================================

def medical_camps(request):

    camps = MedicalCamp.objects.all()

    return render(
        request,
        'medical_camps.html',
        {
            'camps': camps
        }
    )


# =========================================================
# ADMIN DASHBOARD
# =========================================================

@staff_member_required(
    login_url='/admin/login/'
)
def dashboard(request):

    # Total Requests
    total_requests = EmergencyRequest.objects.count()

    # Ambulance Requests
    ambulance_requests = EmergencyRequest.objects.filter(
        request_type='Ambulance'
    ).count()

    # Priority
    critical_requests = EmergencyRequest.objects.filter(
        priority='Critical'
    ).count()

    serious_requests = EmergencyRequest.objects.filter(
        priority='Serious'
    ).count()

    normal_requests = EmergencyRequest.objects.filter(
        priority='Normal'
    ).count()

    # Status
    pending_requests = EmergencyRequest.objects.filter(
        status='Pending'
    ).count()

    assigned_requests = EmergencyRequest.objects.filter(
        status='Assigned'
    ).count()

    resolved_requests = EmergencyRequest.objects.filter(
        status='Resolved'
    ).count()

    # Ambulances
    available_ambulances = Ambulance.objects.filter(
        available=True
    ).count()

    total_ambulances = Ambulance.objects.count()

    # Lost & Found
    lost_found_reports = LostFound.objects.count()

    # Medical Camps
    medical_camps_count = MedicalCamp.objects.count()

    # Emergency Locations
    emergency_locations = (
        EmergencyRequest.objects
        .exclude(latitude__isnull=True)
        .exclude(longitude__isnull=True)
        .exclude(latitude='')
        .exclude(longitude='')
        .order_by('-created_at')
    )

    # Lost & Found People
    lost_found_people = (
        LostFound.objects.all()
        .order_by('-created_at')
    )

    context = {

        'total_requests': total_requests,

        'ambulance_requests': ambulance_requests,

        'critical_requests': critical_requests,

        'serious_requests': serious_requests,

        'normal_requests': normal_requests,

        'pending_requests': pending_requests,

        'assigned_requests': assigned_requests,

        'resolved_requests': resolved_requests,

        'available_ambulances': available_ambulances,

        'total_ambulances': total_ambulances,

        'lost_found_reports': lost_found_reports,

        'medical_camps_count': medical_camps_count,

        'emergency_locations': emergency_locations,

        'lost_found_people': lost_found_people,

    }

    return render(
        request,
        'dashboard.html',
        context
    )