// Questions only: the model works out every answer. From data/dev.jsonl and data/local_test.jsonl in this repository.
export const QUESTION_GROUPS = [
  {
    label: 'Types the model trained on',
    questions: [
      {
        name: 'Compound interest',
        text: "Find the compound interest on ₹9,000 for 2 years at 4% per annum, compounded annually. Give the exact value. Answer with just the number, rounded to 2 decimal places if needed.",
      },
      {
        name: 'Blood relation',
        text: "Gaurav is Ravi's father. Ravi is Asha's brother. Assume every marriage is between a man and a woman, nobody has married more than once, there are no step- or half-relations, and there are no family links other than those implied by the statements. What is Gaurav to Asha? Complete the sentence \"Gaurav is Asha's ____.\" Choose one word from: father, mother, son, daughter, brother, sister, grandfather, grandmother, grandson, granddaughter, uncle, aunt, nephew, niece, husband, wife, cousin, father-in-law, mother-in-law, son-in-law, daughter-in-law, brother-in-law, sister-in-law. Answer with just the word.",
      },
      {
        name: 'Class end time',
        text: "A class starts at 08:40 and lasts 2 hours 25 minutes. At what time does it end? Answer in 24-hour HH:MM format.",
      },
      {
        name: 'Secret code',
        text: "In a certain code, each word is written as a list of numbers, one number per letter, separated by hyphens. LEAF is coded as 8-3-7-14. Decode 7-5-11-18-21. Answer with just the word in capital letters.",
      },
      {
        name: 'Walking distance',
        text: "Dev starts from home and walks 10 km towards the East. Then Dev turns left and walks 12 km. Then Dev turns left and walks 5 km. What is the straight-line distance (in km) between Dev's final position and home? Answer with just the integer.",
      },
      {
        name: 'Hobby schedule',
        text: "Four friends, Rahul, Tanvi, Ravi and Riya, each attend one hobby class this week, on four different days from Monday to Thursday (one class per day). Each friend attends a different class: Cooking, Drama, Painting and Swimming.\nClues:\n1. Riya attends the Drama class.\n2. Rahul's class is on Monday.\n3. Tanvi attends the Swimming class.\n4. The Swimming class is on Thursday.\n5. The Cooking class is on Wednesday.\nWho attends the Cooking class? Answer with just the name.",
      },
      {
        name: 'Round table',
        text: "At a team dinner, five colleagues, Neha, Nisha, Aditi, Yash and Sneha, sit around a round table at equal distances, each facing the centre. Left and right are from each person's own point of view as they face the centre.\n\n1. Nisha is seated immediately to Sneha's left.\n2. Yash sits between Neha and Nisha, next to both of them.\n\nWho sits immediately to the left of Aditi? Answer with just the name.",
      },
      {
        name: 'Number series',
        text: "Complete the number series: 2, 3, 5, 9, 17, 33, ? Answer with just the integer.",
      },
    ],
  },
  {
    label: 'New types for the model',
    questions: [
      {
        name: 'Choosing a team',
        text: "A team of four must be chosen from Gauri, Isha, Manav, Neha, Swati and Yash. Neha and Yash cannot both be chosen. Isha and Yash cannot both be chosen. Neha and Manav cannot both be chosen. If Isha is chosen, Swati must be chosen. Isha and Gauri cannot both be chosen. Which one of Isha, Manav and Swati is not in the team? Give only the name.",
      },
      {
        name: 'Swapping items',
        text: "Ravi has a cup, Asha has a hat, Riya has a book. Ravi and Riya swap what they hold. Ravi and Asha swap what they hold. Ravi and Riya swap what they hold. Riya and Ravi swap what they hold. What does Riya hold at the end? Answer with just the word.",
      },
      {
        name: 'Who broke the window',
        text: "One of Tara, Farhan and Dev broke the window. Tara says: \"I did it.\" Farhan says: \"Tara did it.\" Dev says: \"I did it.\" Exactly one of these statements is true. Who broke the window? Answer with just the name.",
      },
      {
        name: 'Letter sum',
        text: "In the sum BF + BC = CCG, each letter stands for a different digit and no number starts with 0. Which digit does G stand for? Give only the number.",
      },
      {
        name: 'Counting routes',
        text: "In a town with square blocks, Meera walks from home to a shop 4 blocks east and 4 blocks north. She only walks east or north along the streets. How many different routes can she take? Give only the number.",
      },
      {
        name: 'Boat and stream',
        text: "A boat covers 27 km downstream in 3 hours and 9 km upstream in the same time. What is the speed of the stream in km/h? Answer with just the number, rounded to 2 decimal places if needed.",
      },
      {
        name: 'Counting digits',
        text: "The whole numbers from 1 to 47 are written down. How many times is the digit 8 written? Give only the number.",
      },
      {
        name: 'Lamp switches',
        text: "14 lamps, numbered 1 to 14, are all off. Then every lamp whose number is a multiple of 2 is switched to its other state. Then every lamp whose number is a multiple of 3 is switched to its other state. How many lamps are on at the end? Give only the number.",
      },
    ],
  },
]
